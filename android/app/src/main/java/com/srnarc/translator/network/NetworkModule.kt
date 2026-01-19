package com.srnarc.translator.network

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object NetworkModule {
    private const val BASE_URL = "http://10.0.2.2:8000/" 
    private const val WS_URL = "ws://10.0.2.2:8000/ws/"

    private val retrofit = Retrofit.Builder()
        .baseUrl(BASE_URL)
        .addConverterFactory(GsonConverterFactory.create())
        .build()

    val api: ApiService = retrofit.create(ApiService::class.java)
    
    val client = okhttp3.OkHttpClient.Builder().build()
    
    fun createWebSocketRequest(jobId: String): okhttp3.Request {
        return okhttp3.Request.Builder()
            .url("$WS_URL$jobId")
            .build()
    }
}
