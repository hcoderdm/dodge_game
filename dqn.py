# dqn.py

import argparse
import numpy as np
import os
import pygame
import random
import torch
from collections import deque
from datetime import datetime

from _config import (
    DQN_BATCH_SIZE,
    DQN_EPSILON_DECAY,
    DQN_EPSILON_END,
    DQN_EPSILON_START,
    DQN_EPISODE_COUNT_DEFAULT,
    DQN_EPISODE_COUNT_TEST,
    DQN_EPISODE_COUNT_TRAIN,
    DQN_GAMMA,
    DQN_HIDDEN_SIZE,
    DQN_LEARNING_RATE,
    DQN_MAX_STEPS,
    DQN_MEMORY_SIZE,
    DQN_TARGET_UPDATE_FREQUENCY,
    GAME_FPS
)
from _globals import globals


class DQN(torch.nn.Module):
    def __init__(self, obs_dim: int, act_dim: int):
        """
        Deep Q-Network model.

        :param obs_dim: Dimension of the observation space.
        :type obs_dim: int
        :param act_dim: Number of possible actions.
        :type act_dim: int
        """
        super().__init__()
        # Define a simple feedforward neural network for Q-value approximation
        self.net = torch.nn.Sequential(
            torch.nn.Linear(obs_dim, DQN_HIDDEN_SIZE),
            torch.nn.ReLU(),
            torch.nn.Linear(DQN_HIDDEN_SIZE, DQN_HIDDEN_SIZE),
            torch.nn.ReLU(),
            torch.nn.Linear(DQN_HIDDEN_SIZE, DQN_HIDDEN_SIZE),
            torch.nn.ReLU(),
            torch.nn.Linear(DQN_HIDDEN_SIZE, act_dim)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass for the DQN model.

        :param x: Input observation tensor.
        :type x: torch.Tensor
        :return: Q-values for each action.
        :rtype: torch.Tensor
        """
        return self.net(x)


class ReplayBuffer:
    def __init__(self, capacity: int):
        """
        Experience replay buffer for storing transitions.

        :param capacity: Maximum number of transitions to store.
        :type capacity: int
        """
        # Use deque for efficient FIFO buffer with max size
        self.buffer = deque(maxlen=capacity)

    def push(self, state: np.ndarray, action: int, reward: float, next_state: np.ndarray, done: bool):
        """
        Store a transition in the buffer.

        :param state: Current state.
        :type state: np.ndarray
        :param action: Action taken.
        :type action: int
        :param reward: Reward received.
        :type reward: float
        :param next_state: Next state after action.
        :type next_state: np.ndarray
        :param done: Whether the episode ended.
        :type done: bool
        """
        # Store the transition tuple in the buffer
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size: int):
        """
        Sample a batch of transitions from the buffer.

        :param batch_size: Number of samples to return.
        :type batch_size: int
        :return: Tuple of arrays: (states, actions, rewards, next_states, dones)
        :rtype: tuple
        """
        # Randomly sample a batch of transitions for training
        batch = random.sample(self.buffer, batch_size)
        state, action, reward, next_state, done = map(np.array, zip(*batch))
        return state, action, reward, next_state, done

    def __len__(self) -> int:
        """
        Returns the current size of the buffer.

        :return: Number of transitions stored.
        :rtype: int
        """
        return len(self.buffer)


def select_action(state: np.ndarray, policy_net: DQN, epsilon: float, act_dim: int) -> int:
    """
    Selects an action using epsilon-greedy policy.

    :param state: Current state.
    :type state: np.ndarray
    :param policy_net: Q-network.
    :type policy_net: DQN
    :param epsilon: Probability of choosing a random action.
    :type epsilon: float
    :param act_dim: Number of possible actions.
    :type act_dim: int
    :return: Selected action.
    :rtype: int
    """
    # Epsilon-greedy: with probability epsilon, choose random action
    if random.random() < epsilon:
        return random.randrange(act_dim)
    else:
        # Otherwise, choose the action with the highest predicted Q-value
        with torch.no_grad():
            state = torch.FloatTensor(state).unsqueeze(0)  # Add batch dimension
            q_values = policy_net(state)
            return q_values.argmax().item()


def train(env, n_episodes=DQN_EPISODE_COUNT_TRAIN, max_steps=DQN_MAX_STEPS):
    """
    Trains a DQN agent on the provided environment.

    :param env: The RL environment.
    :type env: DodgeEnv
    :param n_episodes: Number of training episodes.
    :type n_episodes: int
    :param max_steps: Maximum steps per episode before truncation.
    :type max_steps: int
    """
    # Initialize networks, optimizer, and replay buffer
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n

    # Initialize policy and target networks
    policy_net = DQN(obs_dim, act_dim)
    target_net = DQN(obs_dim, act_dim)
    target_net.load_state_dict(policy_net.state_dict())  # Synchronize weights
    optimizer = torch.optim.Adam(policy_net.parameters(), lr=DQN_LEARNING_RATE)
    buffer = ReplayBuffer(DQN_MEMORY_SIZE)
 
    epsilon = DQN_EPSILON_START
    # Interpret DQN_EPSILON_DECAY as fraction of training episodes to decay over
    total_decay_episodes = max(1, int(n_episodes * DQN_EPSILON_DECAY))
    steps_done = 0

    for episode in range(n_episodes):
        # Linear per-episode epsilon schedule (computed once per episode)
        frac_episode = min(1.0, episode / total_decay_episodes)
        epsilon = max(
            DQN_EPSILON_END,
            DQN_EPSILON_START - (DQN_EPSILON_START - DQN_EPSILON_END) * frac_episode,
        )

        state, _ = env.reset()
        total_reward = 0
        done = False
        steps_survived = 0
        while not done:
            # Select action using epsilon-greedy policy
            action = select_action(state, policy_net, epsilon, act_dim)
            next_state, reward, terminated, truncated, _ = env.step(action)
            steps_survived += 1

            # End episode if max_steps reached (truncated, no negative reward)
            if steps_survived >= max_steps:
                truncated = True
            done = terminated or truncated
            
            # Store transition in replay buffer
            buffer.push(state, action, reward, next_state, done)
            state = next_state
            total_reward += reward

            # Only train if enough samples in buffer
            if len(buffer) >= DQN_BATCH_SIZE:
                batch = buffer.sample(DQN_BATCH_SIZE)
                states = torch.FloatTensor(batch[0])
                actions = torch.LongTensor(batch[1])
                rewards = torch.FloatTensor(batch[2])
                next_states = torch.FloatTensor(batch[3])
                dones = torch.FloatTensor(batch[4])

                # Compute Q(s,a)
                q_values = policy_net(states).gather(1, actions.unsqueeze(1)).squeeze(1)

                # Double DQN target: use policy_net to select best next action,
                # then evaluate that action with target_net to compute stable targets.
                with torch.no_grad():
                    best_next_actions = policy_net(next_states).argmax(dim=1, keepdim=True)
                    next_q_values = target_net(next_states).gather(1, best_next_actions).squeeze(1)

                expected_q_values = rewards + DQN_GAMMA * next_q_values * (1 - dones)

                # Compute loss and update policy network
                loss = torch.nn.MSELoss()(q_values, expected_q_values.detach())
                optimizer.zero_grad()
                loss.backward()

                # Gradient clipping to avoid occasional exploding gradients
                try:
                    torch.nn.utils.clip_grad_norm_(policy_net.parameters(), 1.0)
                except Exception:
                    # If for some reason clipping isn't available, continue silently
                    pass

                optimizer.step()

            # Periodically update target network to match policy network
            if steps_done % DQN_TARGET_UPDATE_FREQUENCY == 0:
                target_net.load_state_dict(policy_net.state_dict())

            # Advance global step counter (used for target updates)
            steps_done += 1

        print(f"Episode: {episode:4d}, Total Reward: {total_reward:>4.8f}, Steps Survived: {steps_survived:3d} ({(steps_survived/GAME_FPS):.2f} sec)")

    # Save the trained model with timestamp and episode count
    os.makedirs("models", exist_ok=True)
    model_path = os.path.join("models", f"dqn_{datetime.now().strftime('%Y%m%d_%H%M%S')}-{n_episodes}.pt")
    torch.save(policy_net.state_dict(), model_path)
    print(f"Model saved to {model_path}")


def test(env, model_path="models", n_episodes=DQN_EPISODE_COUNT_TEST):
    """
    Tests a trained DQN agent and reports average reward.

    :param env: The RL environment.
    :type env: DodgeEnv
    :param model_path: Path to the trained model file.
    :type model_path: str
    :param n_episodes: Number of episodes to test.
    :type n_episodes: int
    """
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n

    # Load trained policy network
    policy_net = DQN(obs_dim, act_dim)
    policy_net.load_state_dict(torch.load(model_path))
    policy_net.eval()

    total_rewards = []
    for ep in range(n_episodes):
        state, _ = env.reset()
        ep_reward = 0

        done = False
        while not done:
            # Always use greedy policy (epsilon=0) during testing
            action = select_action(state, policy_net, 0.0, act_dim)
            next_state, reward, terminated, truncated, _ = env.step(action)
            env.render()
            done = terminated or truncated
            ep_reward += reward
            state = next_state if not done else state

        total_rewards.append(ep_reward)
        print(f"Episode {ep+1}: Reward = {ep_reward}")

    avg_reward = np.mean(total_rewards)
    print(f"Average reward over {n_episodes} episodes: {avg_reward}")


def show(env, model_path: str):
    """
    Runs the game in real time with the trained DQN agent controlling the player.

    :param env: The RL environment.
    :type env: DodgeEnv
    :param model_path: Path to the trained model file.
    :type model_path: str
    """
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n

    # Load trained policy network for visualization
    policy_net = DQN(obs_dim, act_dim)
    policy_net.load_state_dict(torch.load(model_path))
    policy_net.eval()

    state, _ = env.reset()
    done = False
    running = True
    while running:
        # Handle window close event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                return
        
        # Always use greedy policy (epsilon=0) for visualization
        action = select_action(state, policy_net, 0.0, act_dim)
        next_state, reward, terminated, truncated, _ = env.step(action)
        env.render()
        done = terminated or truncated
        if done:
            # Reset environment on episode end
            state, _ = env.reset()
        else:
            state = next_state

if __name__ == "__main__":
    """
    Command-line interface for training, testing, or visualizing a DQN agent.

    **Usage:**

    .. code-block:: bash

        python dqn.py --train --episodes 1000
        python dqn.py --test --model models/dqn_YYYYMMDD_HHMMSS-1000.pt --episodes 100
        python dqn.py --show --model models/dqn_YYYYMMDD_HHMMSS-1000.pt

    **Options:**

    - ``--train``: Train the DQN agent.
    - ``--test``: Test the DQN agent.
    - ``--show``: Visualize the DQN agent in real time.
    - ``--model``: Path to a trained model file (required for test/show if not using latest).
    - ``--episodes``: Number of episodes (required for train/test).
    - ``--max_steps``: Maximum steps per episode before truncation.

    **Example:**

    .. code-block:: bash

        python dqn.py --train --episodes 1000
        python dqn.py --test --episodes 100
        python dqn.py --show
    """
    from game import ModelGameHandler
    
    parser = argparse.ArgumentParser(description="Train, test, or show DQN agent for DodgeEnv using PyTorch.")
    parser.add_argument("--train", action="store_true", help="Train the DQN agent")
    parser.add_argument("--test", action="store_true", help="Test the DQN agent")
    parser.add_argument("--show", action="store_true", help="Show the DQN agent in real time")
    parser.add_argument("--model", type=str, default=None, help="Path to the trained model")
    parser.add_argument("--episodes", type=int, required=False, help="Number of episodes (required for train and test)")
    parser.add_argument("--max_steps", type=int, default=DQN_MAX_STEPS, help="Maximum steps per episode before truncation")
    args = parser.parse_args()

    env = ModelGameHandler()

    def get_latest_model():
        """
        Returns the most recent DQN model file from the models directory.

        :return: Path to the latest model file, or None if not found.
        :rtype: str | None
        """
        models_dir = "models"
        if not os.path.isdir(models_dir):
            return None
        # Find all model files matching the DQN naming pattern
        model_files = [f for f in os.listdir(models_dir) if f.startswith("dqn_") and f.endswith(".pt")]
        if not model_files:
            return None
        # Sort by datetime in filename (descending, most recent first)
        model_files.sort(reverse=True)
        return os.path.join(models_dir, model_files[0])

    # Training mode
    if args.train:
        if args.episodes is None:
            raise ValueError("--episodes is required for training.")
        train(env, args.episodes, max_steps=args.max_steps)

    # Testing mode
    elif args.test:
        model_path = args.model
        # Use latest model if none specified
        if not model_path:
            model_path = get_latest_model()
            if not model_path:
                print("Error: No trained model found in models/. Please train a model first.")
                exit(1)
            print(f"No model specified. Using most recent model: {model_path}")
        if args.episodes is None:
            raise ValueError("--episodes is required for testing.")
        test(env, model_path, args.episodes)

    # Show mode (visualize agent)
    elif args.show:
        model_path = args.model
        # Use latest model if none specified
        if not model_path:
            model_path = get_latest_model()
            if not model_path:
                print("Error: No trained model found in models/. Please train a model first.")
                exit(1)
            print(f"No model specified. Using most recent model: {model_path}")
        show(env, model_path)

    # No valid flag provided
    else:
        print("Error: You must provide one of the flags --train, --test, or --show.")
        exit(1)