import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.launch
import okhttp3.MultipartBody
import com.srnarc.translator.ui.theme.AgentGreen
import com.srnarc.translator.database.DatabaseModule
import com.srnarc.translator.database.TranslationResult

@Composable
fun DashboardScreen(onCameraClick: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var statusText by remember { mutableStateOf("Ready for input.") }
    var isProcessing by remember { mutableStateOf(false) }
    
    // History State
    val dao = remember { DatabaseModule.provideHistoryDao(context) }
    val historyList by dao.getAll().collectAsState(initial = emptyList())

    val pickerLauncher = rememberFilePicker { filePart ->
        scope.launch {
            isProcessing = true
            statusText = "Uploading ${filePart.body.contentLength()} bytes..."
            try {
                // 1. Upload
                val response = NetworkModule.api.uploadFile(filePart)
                statusText = "JobID: ${response.job_id}\nConnecting to Brain..."
                
                // 2. Save Initial State to DB
                val newEntry = TranslationResult(
                    jobId = response.job_id,
                    filename = response.filename,
                    agentType = response.agent,
                    status = "processing",
                    timestamp = System.currentTimeMillis()
                )
                dao.insert(newEntry)
                
                // 3. Connect WebSocket
                val request = NetworkModule.createWebSocketRequest(response.job_id)
                val listener = object : okhttp3.WebSocketListener() {
                    override fun onMessage(webSocket: okhttp3.WebSocket, text: String) {
                        scope.launch {
                             statusText = text
                             // Update DB if finished (naive check)
                             if (text.startsWith("DONE")) {
                                 dao.updateStatus(response.job_id, "completed", text)
                                 isProcessing = false
                             }
                        }
                    }
                    override fun onClosing(webSocket: okhttp3.WebSocket, code: Int, reason: String) {
                        scope.launch { statusText += "\n[Disconnnectd]" }
                    }
                }
                 NetworkModule.client.newWebSocket(request, listener)
                 
            } catch (e: Exception) {
                statusText = "Upload Failed: ${e.message}"
                isProcessing = false
            }
        }
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .padding(24.dp)
    ) {
        // Top Section: Header & Status
        Column(modifier = Modifier.weight(0.4f)) {
            Text(
                text = "SRNARC.AI",
                style = MaterialTheme.typography.titleLarge,
                color = MaterialTheme.colorScheme.onBackground,
                modifier = Modifier.padding(top = 20.dp, bottom = 20.dp)
            )
            
            Box(
                 modifier = Modifier.fillMaxWidth().weight(1f),
                 contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    if (isProcessing) {
                         CircularProgressIndicator(color = MaterialTheme.colorScheme.onBackground)
                         Spacer(modifier = Modifier.height(16.dp))
                    }
                    Text(
                        text = statusText,
                        style = MaterialTheme.typography.bodyLarge,
                        color = AgentGreen,
                        fontWeight = FontWeight.Bold
                    )
                }
            }
        }
        
        // Middle Section: History List
        Text(text = "RECENT OPERATIONS", style = MaterialTheme.typography.labelSmall, modifier = Modifier.padding(vertical = 8.dp))
        LazyColumn(
            modifier = Modifier
                .weight(0.5f)
                .fillMaxWidth()
                .border(1.dp, MaterialTheme.colorScheme.secondary, RoundedCornerShape(4.dp))
        ) {
            items(historyList) { item ->
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(12.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                   Column {
                       Text(text = item.filename, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Bold)
                       Text(text = item.status.uppercase(), style = MaterialTheme.typography.labelSmall, color = if(item.status == "completed") AgentGreen else Color.Gray)
                   }
                   Text(text = item.agentType, style = MaterialTheme.typography.labelSmall)
                }
                Divider(color = MaterialTheme.colorScheme.secondary)
            }
        }

        // Bottom Section: Controls
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .weight(0.1f)
                .padding(top = 16.dp),
            horizontalArrangement = Arrangement.SpaceEvenly,
            verticalAlignment = Alignment.Bottom
        ) {
            AgentButton(text = "UPLOAD") {
                pickerLauncher.launch(arrayOf("*/*"))
            }
            AgentButton(text = "CAMERA") {
                onCameraClick()
            }
        }
    }
}

@Composable
fun AgentButton(text: String, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(8.dp))
            .border(1.dp, MaterialTheme.colorScheme.onBackground, RoundedCornerShape(8.dp))
            .clickable { onClick() }
            .padding(horizontal = 24.dp, vertical = 16.dp),
        contentAlignment = Alignment.Center
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onBackground,
            letterSpacing = 1.sp
        )
    }
}
