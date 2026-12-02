# Ghost Catcher 👻

**An AR Ghost-Catching Game Using Computer Vision and Hand Tracking**

Catch floating ghosts using natural hand gestures detected through your webcam! No controllers needed - just pinch your fingers together to grab ghosts and deliver them to a magical container.

![Python](https://img.shields.io/badge/python-3.14-blue.svg)
![Tests](https://img.shields.io/badge/tests-60%2F60-brightgreen.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

---

## 🎮 About The Project

Ghost Catcher is a webcam-based augmented reality game that uses computer vision to track your hands in real-time. Pinch your thumb and index finger together to grab floating ghosts, carry them to the central container, and collect 10 ghosts before time runs out!

### Key Features

- 🖐️ **Real-time Hand Tracking** - MediaPipe-powered hand landmark detection
- ✊ **Pinch Gestures** - Natural grab/release mechanics with hysteresis
- 👻 **Dynamic Ghost System** - Floating, animated ghosts with physics
- ⏱️ **Timed Challenge** - 60 seconds to collect 10 ghosts
- 👐 **Two-Hand Support** - Use both hands independently
- 🎯 **Score & Timer** - Track your progress in real-time
- 📹 **Live Camera Feed** - Your webcam becomes the game background

---

## 🎥 Demo

*(Add a GIF or video demo here if you have one)*

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.14+** (or compatible version)
- **Webcam** (built-in or USB)
- **Windows 10/11** (primary target, may work on other platforms)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Ghost_Catcher_Game.git
   cd Ghost_Catcher_Game
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**
   
   Windows (PowerShell):
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   
   Windows (Command Prompt):
   ```cmd
   .venv\Scripts\activate.bat
   ```
   
   Linux/Mac:
   ```bash
   source .venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Download the MediaPipe hand tracking model**
   
   Download `hand_landmarker.task` (7.5 MB) from:
   ```
   https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
   ```
   
   Place it in: `assets/models/hand_landmarker.task`

---

## 🎯 How to Play

### Start the Game

```bash
python main.py
```

### Controls

| Action | Control |
|--------|---------|
| Start Game | `SPACE` |
| Pause/Resume | `P` |
| Restart | `R` |
| Toggle Debug | `F3` |
| Fullscreen | `F11` |
| Exit | `ESC` |

### Hand Gestures

1. **Grab Ghost** - Pinch your thumb and index finger together when near a ghost
2. **Carry Ghost** - Keep fingers pinched and move your hand
3. **Release Ghost** - Open your hand to drop the ghost
4. **Score** - Release ghost inside the central blue container to score!

### Game Rules

- **Goal**: Collect 10 ghosts in 60 seconds
- **Victory**: Reach 10 ghosts before time runs out
- **Game Over**: Timer reaches zero before collecting 10 ghosts
- **Maximum**: Each hand can hold 1 ghost at a time (2 total)

---

## 🧪 Testing

Run the automated test suite:

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

**Current Test Status**: 60/60 tests passing (100% coverage)

---

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.14** | Core application |
| **OpenCV 5.1** | Camera capture and image processing |
| **MediaPipe 1.2.3** | Hand landmark detection |
| **Pygame-CE 2.5.8** | Game rendering and window management |
| **NumPy 2.5.5** | Array operations |
| **Pytest 9.2.0** | Unit testing |

---

## 📁 Project Structure

```
Ghost_Catcher_Game/
│
├── main.py                    # Main game application
├── milestone4_demo.py         # Mouse-controlled demo (no camera)
├── config.py                  # Game configuration
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── PROJECT_SPEC.md           # Complete technical specification
├── .gitignore                # Git ignore rules
│
├── camera/                    # Camera capture module
│   ├── __init__.py
│   └── camera_service.py
│
├── tracking/                  # Hand tracking and gestures
│   ├── __init__.py
│   ├── hand_state.py
│   ├── hand_tracker.py
│   └── gesture_detector.py
│
├── game/                      # Game logic
│   ├── __init__.py
│   ├── game_manager.py
│   ├── ghost.py
│   ├── container.py
│   └── ghost_renderer.py
│
├── assets/                    # Game assets
│   └── models/
│       └── hand_landmarker.task   # (Download separately)
│
└── tests/                     # Automated tests
    ├── test_camera.py
    ├── test_gestures.py
    ├── test_hand_tracking.py
    └── test_game.py
```

---

## 🎨 Development Milestones

- ✅ **Milestone 1**: Live Camera Background
- ✅ **Milestone 2**: Two-Hand Tracking
- ✅ **Milestone 3**: Pinch Gesture Recognition
- ✅ **Milestone 4**: Game Environment
- ✅ **Milestone 5**: Pickup and Collection (Current - Fully Playable!)
- ⬜ **Milestone 6**: Complete Game Polish
- ⬜ **Milestone 7**: Optimization & Effects

---

## 🐛 Known Issues

- Pinch detection requires fingers relatively close together (by design for precision)
- Performance may vary based on lighting conditions
- Best results with contrasting background behind hands

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](#) file for details.

---

## 🙏 Acknowledgments

- **MediaPipe** - Google's hand tracking solution
- **OpenCV** - Computer vision library
- **Pygame Community Edition** - Game development framework
- **OpenCode AI** - Development assistance

---

## 📧 Contact

Your Name - [@your_twitter](https://twitter.com/your_twitter)

Project Link: [https://github.com/YOUR_USERNAME/Ghost_Catcher_Game](https://github.com/YOUR_USERNAME/Ghost_Catcher_Game)

---

## 🎓 Learning Resources

This project demonstrates:
- Real-time computer vision with OpenCV
- Hand gesture recognition with MediaPipe
- Game development with Pygame
- State machines and game loops
- Test-driven development with Pytest
- Modular Python architecture

---

Made with 👻 and Python
