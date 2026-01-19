package com.srnarc.translator.database

import android.content.Context

object DatabaseModule {
    private var database: AppDatabase? = null

    fun provideDatabase(context: Context): AppDatabase {
        return database ?: synchronized(this) {
            val instance = AppDatabase.getDatabase(context)
            database = instance
            instance
        }
    }

    fun provideHistoryDao(context: Context): HistoryDao {
        return provideDatabase(context).historyDao()
    }
}
