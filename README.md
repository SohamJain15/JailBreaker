# Jail Breaker

A top-down 2D stealth game built with **Python** and **Pygame**.

You play as a prisoner trying to escape a guarded maze: collect all keys, avoid intelligent enemies, and reach the exit alive.

## Features

- Smooth top-down movement
- Grid-based maze level
- 3 collectible keys + locked exit objective
- Enemy NPC AI with finite state machine:
  - `PATROL`
  - `CHASE`
  - `SEARCH`
  - `IDLE`
- A* pathfinding for enemy chase/search navigation
- Vision system with wall-blocked line of sight
- Health system (heart HUD)
- In-game timer and score
- Start menu, instructions, game over, and victory screens
- Debug mode (`V`) for AI visualization (state, path, vision radius)

## Tech Stack

- Python 3
- Pygame 2

## Installation

```bash
pip install pygame
```

## Run

```bash
python main.py
```

## Controls

- `W A S D` or `Arrow Keys`: Move
- `V`: Toggle AI debug mode
- `ESC`: Back to menu / quit
- Mouse: Menu button clicks

## Objective

1. Collect all **3 keys**
2. Avoid enemy guards (getting caught costs health)
3. Reach the exit door after unlocking it

## Project Structure

```text
ai_npc_game/
|- main.py
|- settings.py
|- README.md
|- assets/
|  |- player.png
|  |- enemy.png
|  |- wall.png
|  |- floor.png
|  |- key.png
|  `- exit.png
|- ai/
|  |- enemy_ai.py
|  `- pathfinding.py
|- entities/
|  |- player.py
|  |- enemy.py
|  |- key_item.py
|  |- exit_door.py
|  `- particle.py
|- systems/
|  |- vision.py
|  `- collision.py
|- ui/
|  |- menu.py
|  `- hud.py
`- maps/
   `- level1.txt
```

## Notes

- If asset files are missing, the game auto-generates polished placeholder sprites.
- The game is designed to run at **60 FPS**.
