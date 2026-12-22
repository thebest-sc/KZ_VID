# KZ VID

**An experimental AI-powered video generation project.**

KZ VID is an experimental desktop application that turns text prompts into visual content and video files. It includes local generation and a remote server mode.

## ✨ Features

- Text prompt-based generation
- Local generation mode
- Remote server mode
- Automatic MP4 video export
- GPU availability detection
- Simple desktop interface
- Configurable generation settings

## 📋 Requirements

- Windows 10 or Windows 11
- Python 3.12 (recommended)
- Internet connection for initial model downloads
- Sufficient RAM and storage space

A compatible GPU may improve performance. GPU acceleration depends on the installed software and hardware.

## 📥 Installation

### 1. Clone the repository

```bash
git clone https://github.com/thebest-sc/KZ_VID.git
```

### 2. Open the project folder

```bash
cd KZ_VID
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Start KZ VID

```bash
python main.py
```

The application should now open.

## 🖥️ Local Mode

1. Open KZ VID.
2. Enter a text prompt.
3. Select Local Mode.
4. Start generation.
5. Find the exported video in the `output` folder.

The required image model may be downloaded automatically during the first run.

## 🌐 Remote Mode

KZ VID also includes a separate server component.

### Start the server

Open a terminal in the `KZ_VID_SERVER` folder:

```bash
cd KZ_VID_SERVER
python -m pip install -r requirements.txt
python main.py
```

The server runs locally at:

```text
http://127.0.0.1:8000
```

### Connect from the application

1. Open KZ VID in another terminal.
2. Open Settings.
3. Select Remote Mode.
4. Enable remote usage.
5. Enter the server URL:

```text
http://127.0.0.1:8000
```

6. Test the connection.
7. Save the settings and start generation.

**Security:** The included server binds to localhost by default. Do not expose it directly to the public internet. Public deployments require HTTPS, authentication and appropriate access controls.

## 📁 Project Structure

```text
KZ_VID/
├── engine/
├── model/
├── ui/
├── KZ_VID_SERVER/
├── weights/
├── output/
├── main.py
├── requirements.txt
├── test_encoder.py
└── test_visual.py
```

## ⚠️ Current Development Status

KZ VID is an experimental project and is still under development.

The current local pipeline generates a still image and converts it into an MP4 with a zoom effect. It does not yet generate true continuous AI video motion.

The temporal engine and other video-generation components are experimental.

## 🚀 Future Plans

- Real AI video generation
- Improved GPU acceleration
- Better temporal consistency
- More generation settings
- Improved remote infrastructure

## 👨‍💻 Developer

Created by **thebest-sc**.

GitHub: https://github.com/thebest-sc

## 📜 License

Check the repository's license before redistributing or modifying this project.
