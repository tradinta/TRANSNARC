package com.srnarc.translator.database

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import kotlinx.coroutines.flow.Flow

@Dao
interface HistoryDao {
    @Query("SELECT * FROM history ORDER BY timestamp DESC")
    fun getAll(): Flow<List<TranslationResult>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(result: TranslationResult)
    
    @Query("UPDATE history SET status = :status, resultPreview = :preview WHERE jobId = :id")
    suspend fun updateStatus(id: String, status: String, preview: String?)
}
