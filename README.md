# Neural Pong

Pong, but one of the paddles is controlled by a neural network I wrote from scratch — no PyTorch, no TensorFlow, just numpy. Forward pass, backprop, Adam, the whole training loop, all hand-rolled so I'd actually understand what's going on instead of just importing `model.fit()`.

![gameplay screenshot](./docs/image.png)


## Table of contents

- [What's in here](#whats-in-here)
- [Requirements](#requirements)
- [Playing the game](#playing-the-game)
- [Training the AI](#training-the-ai)
- [How the AI works](#how-the-ai-works)
- [Project structure](#project-structure)
- [Known limitations](#known-limitations)
- [Why build it this way](#why-build-it-this-way)
- [License](#license)

## What's in here

- A working Pong game (paddles, ball physics, bounce angle based on where the ball hits the paddle, scoring, a little pre-game setup menu)
- A neural network — dense layers, ReLU, softmax — written from scratch in numpy
- An Adam optimizer, also from scratch
- A policy gradient training loop (REINFORCE, discounted rewards, a normalized/clipped advantage, entropy regularization, reward shaping)
- A headless training script so you're not stuck training at 60fps in a window
- The option to play against the trained AI, against the scripted computer, or against a friend

## Requirements

- `Python 3.10+`
- `pygame`
- `numpy`

```bash
pip install pygame numpy
```

If you're using a virtual environment:

```bash
# Windows (PowerShell)
./myenv/bin/Activate.ps1

python main.py
```

## Playing the game

```bash
python main.py
```

You'll get a short setup in the terminal before the window opens:

```
Select Game Mode:
1. Player vs Player
2. Player vs Neural Network
3. Player vs Computer
4. Computer vs Neural Network
```

Player 1 is always the left paddle, Player 2 is always the right paddle:

| Mode | Player 1 (left) | Player 2 (right) |
|---|---|---|
| 1 | Human | Human |
| 2 | Human | Neural Network |
| 3 | Human | Computer |
| 4 | Computer | Neural Network |

After picking a mode you'll be asked for player names (only for whichever sides are human), how many points win the match, and whether to run fullscreen or windowed.

### Controls

| Key | Action |
|---|---|
| `Z` | Player 1 up |
| `S` | Player 1 down |
| `Up Arrow` | Player 2 up |
| `Down Arrow` | Player 2 down |
| `Esc` | Quit |

Keys only do anything for a side that's actually set to human in the mode you picked.

## Training the AI

Training runs separately from the game, in `train.py`, with no rendering and no frame cap, so it can get through a lot of episodes quickly.

```bash
python train.py
```

Every so often (`save_every` episodes) it prints a progress line:

```
episode   5000  win rate:  34.2%  (342W/658L)  ai_hits: 890  ai_hit_rate:  89.0%
... 640.2 episodes/sec ...
```

- **win rate** — how often the AI actually wins a point against the computer opponent
- **ai_hits / hit_rate** — how often it gets its paddle on the ball at all, separate from whether the point is won

Weights get saved periodically to `.npy` files in the project root, and load back in automatically the next time you run `train.py` or `main.py` — so training resumes where it left off rather than starting over.

To start completely fresh:

```bash
rm dense1_weights.npy dense1_biases.npy dense2_weights.npy dense2_biases.npy
```

### Tuning the opponent

`settings.py` controls how tough the scripted computer plays:

```python
COMPUTER_LEVEL = 0.7       # chance it reacts on a given frame, 0-1
COMPUTER_TOLERANCE = 30    # how far off it lets the ball get before bothering to move
```

Lower tolerance and a higher reaction chance make it sharper. If you're training from nothing, it's worth starting easy and tightening these as the AI gets better.

## How the AI works

**State** — every frame the network sees a small vector: the ball's x/y position, the ball's x/y velocity, its own paddle's y, and the opponent's paddle's y. Everything's normalized to roughly 0–1 before going in, which made training noticeably steadier than feeding it raw pixel coordinates.

**Network** — nothing fancy:

```
6 inputs → Dense(64) → ReLU → Dense(3) → Softmax
```

The three outputs are the probability of moving up, staying, or moving down. While training, the action is sampled from that distribution so it keeps exploring; when just watching it play, it takes whichever action has the highest probability.

**Learning algorithm** — this is policy gradients (REINFORCE), not Q-learning. Roughly:

1. Play out an episode, keeping track of every state, the action taken, and the reward that followed.
2. Discount the rewards backward through the episode, so actions right before a point get more credit than ones from way earlier in the rally.
3. Normalize and clip the resulting advantages so a single wild episode can't blow up training.
4. Push the network toward the actions that led to good outcomes and away from the ones that led to bad ones — same softmax/cross-entropy gradient you'd use for classification, just scaled by the reward instead of a fixed label.
5. Add a small entropy bonus so the policy doesn't collapse into always picking the same action, which is a pretty common failure mode with plain policy gradients.

**Reward shaping** — win/loss alone (+3/-3) turned out to be too rare a signal for the AI to learn much from in reasonable time, so there's a bit more on top:

| Event | Reward |
|---|---|
| Win a point | `+3` |
| Lose a point | `-3` |
| Clean hit on the paddle face | `+0.3` |
| Graze the top/bottom edge of the paddle | `-0.3` |

## Project structure

```
main.py            # the playable game
train.py           # headless training loop
settings.py         # tunable constants — screen size, speeds, difficulty, etc.
ball.py             # ball physics, collisions, bounce angles
player.py           # paddle class
computerPlayer.py   # scripted opponent
neuronPlayer.py      # the network, optimizer, and training/inference logic
```

## Known limitations

- Trained from scratch on CPU with numpy — this isn't trying to be competitive with anything built on a real deep learning framework, that was never the goal.
- The scripted opponent is deliberately beatable, not the strongest Pong AI possible — it exists to give the neural network something it can actually learn to beat.
- Policy gradients are noisy by nature. A jagged win-rate graph from one save interval to the next is normal — look at the trend over thousands of episodes, not any single number.

## Why build it this way

To learn and understand it instead of importing PyTorch.

## License

MIT