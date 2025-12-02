# dqn.py


import argparse
import pygame
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import random
from collections import deque
import os
from datetime import datetime

from env import DodgeEnv

from _helpers import *
from _config import (
    DQN_GAMMA,
    DQN_LEARNING_RATE,
    DQN_BATCH_SIZE,
    DQN_MEMORY_SIZE,
    DQN_EPSILON_START,
    DQN_EPSILON_END,
    DQN_EPSILON_DECAY,
    DQN_TARGET_UPDATE,
    DQN_EPISODE_COUNT_DEFAULT,
    DQN_EPISODE_COUNT_TRAIN,
    DQN_EPISODE_COUNT_TEST,
    DQN_HIDDEN_SIZE,
    GAME_FPS,
    DQN_MAX_STEPS
)


class DQN(nn.Module):
    def __init__(self, obs_dim: int, act_dim: int):
        """
        Deep Q-Network model.
        Args:
            obs_dim (int): Dimension of the observation space.
            act_dim (int): Number of possible actions.
        """
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, DQN_HIDDEN_SIZE),
            nn.ReLU(),
            nn.Linear(DQN_HIDDEN_SIZE, DQN_HIDDEN_SIZE),
            nn.ReLU(),
            nn.Linear(DQN_HIDDEN_SIZE, DQN_HIDDEN_SIZE),
            nn.ReLU(),
            nn.Linear(DQN_HIDDEN_SIZE, act_dim)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass for the DQN model.
        Args:
            x (torch.Tensor): Input observation tensor.
        Returns:
            torch.Tensor: Q-values for each action.
        """
        return self.net(x)


class ReplayBuffer:
    def __init__(self, capacity: int):
        """
        Experience replay buffer for storing transitions.
        Args:
            capacity (int): Maximum number of transitions to store.
        """
        self.buffer = deque(maxlen=capacity)

    def push(self, state: np.ndarray, action: int, reward: float, next_state: np.ndarray, done: bool):
        """
        Store a transition in the buffer.
        Args:
            state (np.ndarray): Current state.
            action (int): Action taken.
            reward (float): Reward received.
            next_state (np.ndarray): Next state after action.
            done (bool): Whether the episode ended.
        """
        self.buffer.append((state, action, reward, next_state, done))

    def sample(self, batch_size: int):
        """
        Sample a batch of transitions from the buffer.
        Args:
            batch_size (int): Number of samples to return.
        Returns:
            Tuple of arrays: (states, actions, rewards, next_states, dones)
        """
        batch = random.sample(self.buffer, batch_size)
        state, action, reward, next_state, done = map(np.array, zip(*batch))
        return state, action, reward, next_state, done

    def __len__(self) -> int:
        """
        Returns the current size of the buffer.
        Returns:
            int: Number of transitions stored.
        """
        return len(self.buffer)


def select_action(state: np.ndarray, policy_net: DQN, epsilon: float, act_dim: int) -> int:
    """
    Selects an action using epsilon-greedy policy.
    Args:
        state (np.ndarray): Current state.
        policy_net (DQN): Q-network.
        epsilon (float): Probability of choosing a random action.
        act_dim (int): Number of possible actions.
    Returns:
        int: Selected action.
    """
    if random.random() < epsilon:
        return random.randrange(act_dim)
    else:
        with torch.no_grad():
            state = torch.FloatTensor(state).unsqueeze(0)
            q_values = policy_net(state)
            return q_values.argmax().item()


def train(env, n_episodes=DQN_EPISODE_COUNT_TRAIN, max_steps=DQN_MAX_STEPS):
    """
    Trains a DQN agent on the provided environment.
    Args:
        env (DodgeEnv): The RL environment.
        n_episodes (int): Number of training episodes.
    """
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n

    policy_net = DQN(obs_dim, act_dim)
    target_net = DQN(obs_dim, act_dim)
    target_net.load_state_dict(policy_net.state_dict())
    optimizer = optim.Adam(policy_net.parameters(), lr=DQN_LEARNING_RATE)
    buffer = ReplayBuffer(DQN_MEMORY_SIZE)

    epsilon = DQN_EPSILON_START
    epsilon_decay = n_episodes * DQN_EPSILON_DECAY
    steps_done = 0

    for episode in range(n_episodes):
        state, _ = env.reset()
        total_reward = 0
        done = False
        steps_survived = 0
        while not done:
            action = select_action(state, policy_net, epsilon, act_dim)
            next_state, reward, terminated, truncated, _ = env.step(action)
            steps_survived += 1
            # End episode if max_steps reached (truncated, no negative reward)
            if steps_survived >= max_steps:
                truncated = True
            done = terminated or truncated
            buffer.push(state, action, reward, next_state, done)
            state = next_state
            total_reward += reward

            # Training step
            if len(buffer) >= DQN_BATCH_SIZE:
                batch = buffer.sample(DQN_BATCH_SIZE)
                states = torch.FloatTensor(batch[0])
                actions = torch.LongTensor(batch[1])
                rewards = torch.FloatTensor(batch[2])
                next_states = torch.FloatTensor(batch[3])
                dones = torch.FloatTensor(batch[4])

                q_values = policy_net(states).gather(1, actions.unsqueeze(1)).squeeze(1)
                next_q_values = target_net(next_states).max(1)[0]
                expected_q_values = rewards + DQN_GAMMA * next_q_values * (1 - dones)

                loss = nn.MSELoss()(q_values, expected_q_values.detach())
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

            # Update target network
            if steps_done % DQN_TARGET_UPDATE == 0:
                target_net.load_state_dict(policy_net.state_dict())

            # Epsilon decay
            epsilon = max(DQN_EPSILON_END, DQN_EPSILON_START - steps_done / epsilon_decay)
            steps_done += 1

        print(f"Episode {episode}, Total Reward: {total_reward}, Steps Survived: {steps_survived} ({(steps_survived/GAME_FPS):.2f} sec)")

    # Save model
    os.makedirs("models", exist_ok=True)
    model_path = os.path.join("models", f"dqn_{datetime.now().strftime('%Y%m%d_%H%M%S')}-{n_episodes}.pt")
    torch.save(policy_net.state_dict(), model_path)
    print(f"Model saved to {model_path}")


def test(env, model_path="models", n_episodes=DQN_EPISODE_COUNT_TEST):
    """
    Tests a trained DQN agent and reports average reward.
    Args:
        env (DodgeEnv): The RL environment.
        model_path (str): Path to the trained model file.
        n_episodes (int): Number of episodes to test.
    """
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n
    policy_net = DQN(obs_dim, act_dim)
    policy_net.load_state_dict(torch.load(model_path))
    policy_net.eval()
    total_rewards = []
    for ep in range(n_episodes):
        state, _ = env.reset()
        ep_reward = 0
        done = False
        while not done:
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
    Args:
        env (DodgeEnv): The RL environment.
        model_path (str): Path to the trained model file.
    """
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n
    policy_net = DQN(obs_dim, act_dim)
    policy_net.load_state_dict(torch.load(model_path))
    policy_net.eval()
    state, _ = env.reset()
    done = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                return
        action = select_action(state, policy_net, 0.0, act_dim)
        next_state, reward, terminated, truncated, _ = env.step(action)
        env.render()
        done = terminated or truncated
        if done:
            state, _ = env.reset()
        else:
            state = next_state

if __name__ == "__main__":
    """
    
    """
    parser = argparse.ArgumentParser(description="Train, test, or show DQN agent for DodgeEnv using PyTorch.")
    parser.add_argument('--train', action='store_true', help='Train the DQN agent')
    parser.add_argument('--test', action='store_true', help='Test the DQN agent')
    parser.add_argument('--show', action='store_true', help='Show the DQN agent in real time')
    parser.add_argument('--model', type=str, default=None, help='Path to the trained model')
    parser.add_argument('--episodes', type=int, required=False, help='Number of episodes (required for train and test)')
    parser.add_argument('--max_steps', type=int, default=DQN_MAX_STEPS, help='Maximum steps per episode before truncation')
    args = parser.parse_args()

    env = DodgeEnv()

    def get_latest_model():
        """
        
        """
        models_dir = "models"
        if not os.path.isdir(models_dir):
            return None
        model_files = [f for f in os.listdir(models_dir) if f.startswith("dqn_") and f.endswith(".pt")]
        if not model_files:
            return None
        # Sort by datetime in filename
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