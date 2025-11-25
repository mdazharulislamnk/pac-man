# Pac-Man Python By Azhar🎮

A complete, playable clone of Pac-Man written in Python using the **pygame** library.  
This version includes sound effects, ghost AI, power pellets, multiple lives, and a scoring system.

---

## ✨ Features
- **Classic Gameplay**: Navigate the maze, eat dots, and avoid ghosts.  
- **Power Pellets**: Eat the large flashing dots to turn the tables and eat the ghosts!  
- **Sound Effects**: Procedurally generated sound effects (no external audio files required).  
- **Lives System**: You start with 3 lives.  
- **Game States**: Start Screen, Main Game, Win, and Game Over screens.  

---

## 📋 Prerequisites
- Python installed on your machine  
- `pygame` library  

---

## ⚙️ Install Dependencies
Open your terminal or command prompt and run:

```bash
pip install pygame

## ▶️ How to Run
1. Save the game code as `pacman.py`.  
2. Open your terminal in the folder containing the file.  
3. Run the following command:

```bash
python pacman.py


## 🎮 Controls
- **Arrow Keys:** Move Pac-Man (Up, Down, Left, Right)  
- **SPACE:** Start the game from the menu  
- **R:** Restart the game after a Win or Game Over  
- **Q:** Quit the game  

---

## 🖥️ How to Create an Executable (.exe)
You can convert this script into a standalone `.exe` file that runs on computers without Python installed using **PyInstaller**.

### 1. Install PyInstaller
```bash
pip install pyinstaller

### 2. Build the EXE
Run the following command in your terminal:

```bash
pyinstaller --onefile --windowed --name="PacMan" pacman.py

- **--onefile**: Bundles everything into a single `.exe` file  
- **--windowed**: Prevents a black command console from appearing behind the game window  
- **--name="PacMan"**: Names your executable `PacMan.exe`  

### 3. Locate the File
Once the process finishes, you will find your `PacMan.exe` inside the **dist** folder created in your project directory.


### 📸 Screenshots

#### Game Start Screen
![Start Screen](images/1.png)

#### Gameplay
![Gameplay](images/2.png)
