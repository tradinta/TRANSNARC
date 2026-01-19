package com.srnarc.translator.database

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "history")
data class TranslationResult(
    @PrimaryKey val jobId: String,
    val filename: String,
    val agentType: String,
    val status: String, // "processing", "completed", "failed"
    val timestamp: Long,
    val resultPreview: String? = null, // e.g., first 100 chars of translation
    val localPath: String? = null // path to downloaded result
)
