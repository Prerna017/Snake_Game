# 🐍 Snake Reborn Advanced

A highly advanced, feature-rich Snake game built in Python using the Kivy framework, optimized for both desktop and Android deployment.

## 🌟 Features
- **Realistic Snake Mechanics**: Smooth movement, blinking eyes, and accurate directional tracking.
- **AI-Controlled Enemy Snake**: A competitor snake that intelligently navigates the board.
- **Dynamic Power-ups**: Features cool items like anti-gravity and speed manipulators, integrated with a live UI countdown.
- **Visual Enhancements**: Eye-catching graphics with neon glow trails and gradient body coloring.
- **Robust Scoring System & Leaderboard**: A persistent leaderboard using local storage to remember your highest scores.
- **Auto Audio Generation**: Sound effects (`eat.wav`, `die.wav`) are mathematically synthesized upon start, saving space and avoiding the need for external asset downloads.

---

## 🏗️ How This Project Was Made

This project was developed with a modular and scalable architecture:

- **`main.py`**: The foundational entry point. It orchestrates the Kivy application and defines the `ScreenManager` which cycles between the Start, Game, Game Over, and Leaderboard screens.
- **`screens.py`**: Manages all the UI boundaries and main loop interactions for the individual parts of the app lifecycle.
- **`game_objects.py`**: The heart of the game logic. It defines the Player's Snake, the AI-driven Enemy Snake, and the logic handling Power-ups and food objects.
- **`settings.py`**: A centralized configuration file for variables like game speed, grid sizes, and hex color codes.
- **`storage.py`**: Handles persistent data. It reads from and writes to local files to securely maintain high scores.
- **`generate_sounds.py`**: A specialized algorithmic audio script that creates required `.wav` assets whenever they are missing.
- **`buildozer.spec`**: Configuration settings explicitly tailored to bundle the game perfectly into a standalone runnable Android application (APK).

---

## 💻 Commands Run While Making the Project

During the initial creation and authoring phase, the following commands were established to build and structure everything from scratch:

**1. Create Project and Environment:**
```bash
mkdir SnakeGamePython
cd SnakeGamePython
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

**2. Install Core UI Packages:**
The main framework requirement is Kivy.
```bash
pip install kivy
# Or simply using the included requirements file:
pip install -r requirements.txt
```

**3. Initializing Android Deployment Pipeline:**
Buildozer was used to scaffold the Android build pipeline (`buildozer.spec` was generated and subsequently tweaked).
```bash
pip install buildozer
buildozer init
```

---

## 🚀 How to Run the Project

You can run this project either natively on your desktop or compile it to an Android device.

### 🎮 Running Locally on Desktop
Open your terminal (CMD, PowerShell, or Git Bash), navigate to the `SnakeGamePython` directory, and make sure Kivy is installed. Then simply run:

```bash
# 1. Install dependencies (if you haven't already)
pip install -r requirements.txt

# 2. Run the actual game
python main.py
```
*(When you execute `main.py`, the system will automatically generate the required `.wav` files into a `sounds/` directory if they do not exist already).*

### 📱 Building and Deploying to Android
*(Requires a Linux, macOS, or WSL-based environment)*

If you wish to build the Android application (`.apk`) and play it directly on your phone:
1. Ensure your Android device is plugged in via USB and **USB Debugging** is turned on.
2. Run the Buildozer command that builds, installs to the device, and opens the app:

```bash
buildozer android debug deploy run
```
