import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import com.srnarc.translator.ui.DashboardScreen
import com.srnarc.translator.ui.theme.SRNARCTranslatorTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            SRNARCTranslatorTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                   var currentScreen by remember { mutableStateOf("dashboard") }
                   
                   when(currentScreen) {
                       "dashboard" -> DashboardScreen(
                           onCameraClick = { currentScreen = "camera" }
                       )
                       "camera" -> com.srnarc.translator.ui.CameraScreen() 
                       // In a real app we'd pass a "onBack" callback to CameraScreen too
                   }
                }
            }
        }
    }
}

@Preview(showBackground = true)
@Composable
fun GreetingPreview() {
    SRNARCTranslatorTheme {
        Greeting("Agent")
    }
}
