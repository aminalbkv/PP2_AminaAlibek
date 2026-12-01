# TSIS 4 — Snake Game

## Project Description

An advanced Snake Game developed using Python, Pygame and PostgreSQL.

## Features

- Username entry and player registration
- PostgreSQL database integration
- Automatic game result saving
- Top 10 leaderboard
- Personal best score
- Food with different point values and timers
- Poison food
- Speed Boost, Slow Motion and Shield power-ups
- Level progression and increasing speed
- Random obstacles starting from Level 3
- Customizable snake RGB color
- Grid and sound settings
- Persistent settings using JSON

## Game Screens

- Main Menu
- Game Over
- Leaderboard
- Settings

## Controls

- Arrow Keys — Move the snake
- Enter — Start the game
- Escape — End the game

## Technologies

- Python
- Pygame
- PostgreSQL
- psycopg2
- JSON
- python-dotenv

## Project Structure

- `main.py` — Game screens and application logic
- `game.py` — Snake game mechanics
- `db.py` — Database operations
- `config.py` — Database configuration
- `schema.sql` — Database tables
- `settings.json` — User preferences
- `.gitignore` — Excluded files

## How to Run

1. Install dependencies: `pip install pygame psycopg2-binary python-dotenv`
2. Create the PostgreSQL database `snake_game`.
3. Execute `schema.sql`.
4. Create a `.env` file with DB_NAME, DB_USER, DB_PASSWORD, DB_HOST and DB_PORT.
5. Run `python3 main.py`.