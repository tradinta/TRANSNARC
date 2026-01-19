# SRNARC Agentic Translator

> **The "All-in-One" Hybrid AI Translator.**
> *Strict Monochrome. Pure Utility. Agentic Power.*

**SRNARC** is a hybrid translation platform that splits the workload between a lightweight, elegant **Android Client** and a powerhouse **Python Backend**. It is designed to handle what mobile apps can't: 4K video subtitles, 500-page PDF layout preservation, and high-fidelity image in-painting.

## 🏗 Architecture
*   **The Controller (Android)**: A native Kotlin/Jetpack Compose app. Handles live Camera AR (ML Kit), file uploads, and real-time process monitoring via WebSockets.
*   **The Brain (Local/Cloud)**: A Dockerized Python (FastAPI + Celery) cluster. Orchestrates specialized "Agents" for different media types using Redis for job management.

## ⚡ Capabilities
| Agent Type | Technology | Capability |
| :--- | :--- | :--- |
| **📄 Document** | `python-docx`, `pypdf` | Full text translation while **preserving complex layouts** (tables, fonts). |
| **🎬 Multimedia** | `FFMPEG`, `OpenAI Whisper` | Extracts audio, transcribes with human-level accuracy, and generates **SRT subtitles**. |
| **🖼 Image** | `Tesseract`, `LaMa` | OCRs text and uses **In-painting** to erase and replace text seamlessly. |
| **💻 Code** | `polib`, `TreeSitter` | Localizes **PO/JSON** files without breaking syntax. |
| **👁 Live AR** | `ML Kit` | Instant on-device camera translation for quick checks. |

## 🛠 Tech Stack
*   **Android**: Kotlin, Jetpack Compose, CameraX, Retrofit, Coil, Room.
*   **Backend**: Python, FastAPI, Celery, Redis, Docker Compose.
*   **AI/Tools**: FFMPEG, Whisper Large V3, Tesseract OCR.

## 🚀 Getting Started
1.  **Start the Brain**:
    ```bash
    docker-compose up --build
    ```
2.  **Run the App**:
    Open `android/` in Android Studio and deploy to your device.
    *(Ensure your phone and PC are on the same Wi-Fi).*
