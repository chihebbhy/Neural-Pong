import ball as b
import player as p
from computerPlayer import computerMove
from neuronPlayer import aiMove, recordReward, markEpisodeEnd, endEpisode, saveWeights
from settings import BALL_RADIUS, HEIGHT, UPKEY, DOWNKEY, WIDTH

BATCH_SIZE = 1
import time
def run_training(num_episodes=100000, save_every=100):
    player1 = p.Player("Player 1", 0)
    player2 = p.Player("Player 2", 1)
    ball = b.Ball()

    previous_distance = None  # Initialize previous distance for reward calculation
    dt = 1 / 20  # fixed time step for training 
    wins = 0
    losses = 0
    ai_hits = 0

    t_start = time.time()
    for episode in range(num_episodes):
        ball.reset()
        player1.reset()
        player2.reset()
        done = False

        while not done:
            move1 = computerMove(ball, player1)
            if move1 == "UP":
                player1.move(UPKEY * dt)
            elif move1 == "DOWN":
                player1.move(DOWNKEY * dt)

            move2 = aiMove(ball, player1, player2, training=True)
            if move2 == "UP":
                player2.move(UPKEY * dt)
            elif move2 == "DOWN":
                player2.move(DOWNKEY * dt)

            prev_vx = ball.velocity.x
            wallTouched = ball.physics(dt, None, player1, player2)

            if wallTouched == "RIGHT":
                recordReward(-3)
                losses += 1
                done = True
            elif wallTouched == "LEFT":
                recordReward(3)
                wins += 1
                done = True
            elif wallTouched == "P2_HIT":
                recordReward(0.3)
                ai_hits += 1
            elif wallTouched == "P2_EDGE":
                recordReward(-0.3)


        markEpisodeEnd()   # mark the boundary for this episode's discounting

        # only train every BATCH_SIZE episodes
        if (episode + 1) % BATCH_SIZE == 0:
            endEpisode()

        if episode % save_every == 0:
            saveWeights()
            total = wins + losses
            win_rate = (wins / total * 100) if total > 0 else 0
            hit_rate = (ai_hits / total * 100) if total > 0 else 0
            print(f"episode {episode:>6}  win rate: {win_rate:5.1f}%  ({wins}W/{losses}L)  "f"ai_hits: {ai_hits}  ai_hit_rate: {hit_rate:5.1f}%")
            wins = losses = ai_hits = 0
            elapsed = time.time() - t_start
            eps_per_sec = save_every / elapsed if episode > 0 else 0
            print(f"... {eps_per_sec:.1f} episodes/sec ...")
            t_start = time.time()

    endEpisode()  # train on any leftover partial batch
    saveWeights()
    print("Training complete.")

def predict_ball_landing_y(ball_pos_x, ball_pos_y, vel_x, vel_y, target_x, height, radius):
    """Predicts the y-position the ball will reach when its x reaches target_x,
    accounting for bounces off the top/bottom walls."""
    if vel_x == 0:
        return ball_pos_y  # not moving toward the paddle, no meaningful prediction

    time_to_reach = (target_x - ball_pos_x) / vel_x
    if time_to_reach < 0:
        return ball_pos_y  # ball moving away from paddle, no useful prediction

    predicted_y = ball_pos_y + vel_y * time_to_reach

    # account for bounces off top (0) and bottom (height) walls
    playable_height = height - 2 * radius
    if playable_height <= 0:
        return ball_pos_y

    # reflect the position using modulo arithmetic (bounce simulation)
    relative_y = (predicted_y - radius) % (2 * playable_height)
    if relative_y > playable_height:
        relative_y = 2 * playable_height - relative_y

    return relative_y + radius

if __name__ == "__main__":
    run_training()