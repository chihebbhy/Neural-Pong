import os

import numpy as np
from settings import SIZE, GAME_SPEED
# ============================================================
# Network building blocks
# ============================================================
class Layer_Dense:
    def __init__(self, n_inputs, n_neurons):
        self.weights = 0.1 * np.random.randn(n_inputs, n_neurons)
        self.biases = np.zeros((1, n_neurons))

    def forward(self, inputs):
        self.inputs = inputs
        self.output = np.dot(inputs, self.weights) + self.biases

    def backward(self, dvalues):
        self.dweights = np.dot(self.inputs.T, dvalues)
        self.dbiases = np.sum(dvalues, axis=0, keepdims=True)
        self.dinputs = np.dot(dvalues, self.weights.T)


class Activation_ReLU:
    def forward(self, inputs):
        self.inputs = inputs
        self.output = np.maximum(0, inputs)

    def backward(self, dvalues):
        self.dinputs = dvalues.copy()
        self.dinputs[self.inputs <= 0] = 0


class Activation_Softmax:
    def forward(self, inputs):
        exp_values = np.exp(inputs - np.max(inputs, axis=1, keepdims=True))
        self.output = exp_values / np.sum(exp_values, axis=1, keepdims=True)


class Optimizer_Adam:
    def __init__(self, learning_rate=0.0005, beta1=0.9, beta2=0.999, epsilon=1e-7):
        self.learning_rate = learning_rate
        self.beta1 = beta1
        self.beta2 = beta2
        self.epsilon = epsilon
        self.iterations = 0

    def update_params(self, layer):
        if not hasattr(layer, 'weight_m'):
            layer.weight_m = np.zeros_like(layer.weights)
            layer.weight_v = np.zeros_like(layer.weights)
            layer.bias_m = np.zeros_like(layer.biases)
            layer.bias_v = np.zeros_like(layer.biases)

        step = self.iterations + 1

        layer.weight_m = self.beta1 * layer.weight_m + (1 - self.beta1) * layer.dweights
        layer.bias_m = self.beta1 * layer.bias_m + (1 - self.beta1) * layer.dbiases
        layer.weight_v = self.beta2 * layer.weight_v + (1 - self.beta2) * layer.dweights**2
        layer.bias_v = self.beta2 * layer.bias_v + (1 - self.beta2) * layer.dbiases**2

        weight_m_c = layer.weight_m / (1 - self.beta1**step)
        bias_m_c = layer.bias_m / (1 - self.beta1**step)
        weight_v_c = layer.weight_v / (1 - self.beta2**step)
        bias_v_c = layer.bias_v / (1 - self.beta2**step)

        layer.weights -= self.learning_rate * weight_m_c / (np.sqrt(weight_v_c) + self.epsilon)
        layer.biases -= self.learning_rate * bias_m_c / (np.sqrt(bias_v_c) + self.epsilon)

    def post_update(self):
        self.iterations += 1


# ============================================================
# Network instance (built once on import)
# ============================================================
dense1 = Layer_Dense(6, 64)
activation1 = Activation_ReLU()
dense2 = Layer_Dense(64, 3)
activation2 = Activation_Softmax()
optimizer = Optimizer_Adam(learning_rate=0.001)

WEIGHTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights")
DENSE1_WEIGHTS_PATH = os.path.join(WEIGHTS_DIR, "dense1_weights.npy")
DENSE1_BIASES_PATH = os.path.join(WEIGHTS_DIR, "dense1_biases.npy")
DENSE2_WEIGHTS_PATH = os.path.join(WEIGHTS_DIR, "dense2_weights.npy")
DENSE2_BIASES_PATH = os.path.join(WEIGHTS_DIR, "dense2_biases.npy")

try:
    dense1.weights = np.load(DENSE1_WEIGHTS_PATH)
    dense1.biases = np.load(DENSE1_BIASES_PATH)
    dense2.weights = np.load(DENSE2_WEIGHTS_PATH)
    dense2.biases = np.load(DENSE2_BIASES_PATH)
    
    print("Loaded trained AI weights.")
except FileNotFoundError:
    print("No trained weights found, AI will play randomly until trained.")

# episode buffers — filled during training, cleared each episode
_episode_states = []
_episode_actions = []
_episode_rewards = []
_episode_boundaries = []
ACTION_MAP = {0: "UP", 1: "STAY", 2: "DOWN"}
SCREEN_W, SCREEN_H = SIZE


# ============================================================
# State encoding
# ============================================================
def _get_state(ball, otherPlayer, aiPlayer):
    return np.array([
        ball.pos.x / SCREEN_W,
        ball.pos.y / SCREEN_H,
        ball.velocity.x / (200 * GAME_SPEED),
        ball.velocity.y / (200 * GAME_SPEED),
        aiPlayer.rect.centery / SCREEN_H,
        otherPlayer.rect.centery / SCREEN_H,
    ])


# ============================================================
# Main move function — call this every frame, same as computerMove
# ============================================================
def aiMove(ball, otherPlayer, aiPlayer, training=False):
    """
    Same interface as computerMove(ball, player).
    Returns "UP", "DOWN", or "STAY".

    If training=True: samples an action (exploration) and records
    the (state, action) pair so it can be trained on later via endEpisode().
    If training=False: plays greedily (best known action), nothing recorded.
    """
    state = _get_state(ball, otherPlayer, aiPlayer)

    dense1.forward(state.reshape(1, -1))
    activation1.forward(dense1.output)
    dense2.forward(activation1.output)
    activation2.forward(dense2.output)
    probs = activation2.output[0]
    if training:
        action = np.random.choice(3, p=probs)
        _episode_states.append(state)
        _episode_actions.append(action)
        _episode_rewards.append(0.0)  # placeholder, filled in by recordReward()
    else:
        action = np.argmax(probs)

    return ACTION_MAP[action]


# ============================================================
# Reward hooks — call these from your game loop during training
# ============================================================
def recordReward(reward):
    """
    Call this whenever something reward-worthy happens for the AI paddle
    on the current frame — e.g. +1 for scoring a point, -1 for being scored on,
    +0.1 for hitting the ball. Adds to the most recent recorded step.
    """
    if _episode_rewards:
        _episode_rewards[-1] += reward

def markEpisodeEnd():
    """Call this at the end of each individual point/episode, BEFORE endEpisode().
    Marks a boundary so discounting doesn't leak reward across separate episodes."""
    _episode_boundaries.append(len(_episode_rewards))

def _discount_rewards(rewards, boundaries, gamma=0.99):
    discounted = np.zeros_like(rewards, dtype=float)
    running_add = 0
    boundary_set = set(boundaries)
    for t in reversed(range(len(rewards))):
        if rewards[t] != 0 or t in boundary_set:
            running_add = 0
        running_add = running_add * gamma + rewards[t]
        discounted[t] = running_add
    return discounted


def endEpisode(entropy_coef=0.01):
    """Trains on everything accumulated since the last call.
    Call this every BATCH_SIZE episodes, not every single episode."""
    if len(_episode_states) == 0:
        return

    rewards = np.array(_episode_rewards, dtype=float)
    discounted = _discount_rewards(rewards, _episode_boundaries, gamma=0.99)

    if discounted.std() > 1e-4:
        discounted = (discounted - discounted.mean()) / (discounted.std() + 1e-8)
        discounted = np.clip(discounted, -5, 5)
    else:
        discounted = discounted - discounted.mean()

    states_arr = np.array(_episode_states)
    actions_arr = np.array(_episode_actions)
    n = len(states_arr)

    dense1.forward(states_arr)
    activation1.forward(dense1.output)
    dense2.forward(activation1.output)
    activation2.forward(dense2.output)
    probs = activation2.output

    one_hot_actions = np.eye(3)[actions_arr]
    advantages = discounted.reshape(-1, 1)

    policy_dinputs = (probs - one_hot_actions) * advantages / n

    log_probs = np.log(np.clip(probs, 1e-7, 1 - 1e-7))
    entropy_per_sample = -np.sum(probs * log_probs, axis=1, keepdims=True)
    entropy_dinputs = -probs * (log_probs + entropy_per_sample)

    dinputs = policy_dinputs - entropy_coef * entropy_dinputs / n

    dense2.backward(dinputs)
    activation1.backward(dense2.dinputs)
    dense1.backward(activation1.dinputs)

    for layer in (dense1, dense2):
        np.clip(layer.dweights, -1, 1, out=layer.dweights)
        np.clip(layer.dbiases, -1, 1, out=layer.dbiases)

    optimizer.update_params(dense1)
    optimizer.update_params(dense2)
    optimizer.post_update()
    _episode_states.clear()
    _episode_actions.clear()
    _episode_rewards.clear()
    _episode_boundaries.clear() 



def saveWeights():
    os.makedirs(WEIGHTS_DIR, exist_ok=True)
    np.save(DENSE1_WEIGHTS_PATH, dense1.weights)
    np.save(DENSE1_BIASES_PATH, dense1.biases)
    np.save(DENSE2_WEIGHTS_PATH, dense2.weights)
    np.save(DENSE2_BIASES_PATH, dense2.biases)
    print(f"Weights saved to {WEIGHTS_DIR}")