package com.srnarc.translator.network

import okhttp3.MultipartBody
import retrofit2.http.GET
import retrofit2.http.Multipart
import retrofit2.http.POST
import retrofit2.http.Part
import retrofit2.http.Path

interface ApiService {
    @GET("/")
    suspend fun checkHealth(): HealthResponse

    @Multipart
    @POST("/upload")
    suspend fun uploadFile(
        @Part file: MultipartBody.Part
    ): UploadResponse

    @GET("/status/{taskId}")
    suspend fun getStatus(@Path("taskId") taskId: String): JobStatusResponse
}

data class HealthResponse(
    val status: String,
    val system: String
)

data class UploadResponse(
    val job_id: String,
    val task_id: String,
    val status: String,
    val agent: String,
    val filename: String
)

data class JobStatusResponse(
    val task_id: String,
    val status: String,
    val result: Any?
)
