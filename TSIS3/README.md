# TSIS 3 — Racer Game

## Description

An advanced racing game developed using Python and Pygame, based on Practice 10 and Practice 11.

## Features

- Player car movement and scrolling road
- Weighted coins with different values
- Dynamic traffic and road obstacles
- Oil spills, moving barriers and speed bumps
- Nitro boost strips
- Safe object spawning
- Progressive difficulty
- Three collectible power-ups: Nitro, Shield and Repair
- Score and distance tracking
- Checkpoints and finish line
- Username entry
- Top 10 leaderboard
- Customizable car color, sound and difficulty
- Persistent settings and leaderboard using JSON

## Power-Ups

| Power-up | Effect |
|---|---|
| Nitro | Increases speed for 4 seconds |
| Shield | Protects against one collision |
| Repair | Removes a road obstacle |

## Controls

- Left Arrow — Move left
- Right Arrow — Move right
- Escape — Return to the main menu
- Mouse — Interact with menu buttons

## Project Structure

- `main.py` — Main application and game screens
- `racer.py` — Game mechanics and rendering
- `ui.py` — Buttons and interface functions
- `persistence.py` — JSON data management
- `settings.json` — Saved game settings
- `leaderboard.json` — Saved player scores

## How to Run

Install Pygame:

`pip install pygame`

Run the game:

`python3 main.py`

## Technologies

Python, Pygame, JSON, Git and GitHub.