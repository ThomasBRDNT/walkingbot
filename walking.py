"""
Auteur : Thomas Bourdinot
Date : 04/02/2026
Version : 1.0.0
Description :
    Ce programme permet d'entrainer un robot à marcher en utilisant la librairie gymnasium.
    Le robot est modélisé en 3D et simulé dans la fenêtre de la simulation.
    Le robot est piloté par une IA qui utilise le modèle PPO.
    Le robot est entrainé pour marcher jusqu'a une certaine distance.
"""

import os
import random
import queue
import pybullet as p
import pybullet_data
import numpy as np
import gymnasium as gym
from gymnasium import spaces
import time
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import SubprocVecEnv, VecMonitor, VecNormalize
from stable_baselines3.common.callbacks import CheckpointCallback, CallbackList, BaseCallback

class WalkingBot(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 240}

    def __init__(self, render_mode="human"):
        super().__init__()

        self.render_mode = render_mode
        self.action_space = spaces.Box(-1.0, 1.0, shape=(9,), dtype=np.float32)

        
        # Déconnecter toute connexion PyBullet existante
        if p.isConnected():
            p.disconnect()
        
        # PyBullet - connexion d'abord !
        if self.render_mode == "human":
            p.connect(p.GUI)
            p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)
        else:
            p.connect(p.DIRECT)
        
        # Puis configuration
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -10)


        # Charger le plan au sol de PyBullet
        self.planeId = p.loadURDF("plane.urdf")
        
        # Charger le robot quadrupède simplifié
        script_dir = os.path.dirname(os.path.abspath(__file__))
        robot_path = os.path.join(script_dir, "assets", "simple_quadruped.urdf")
        self.RobotId = p.loadURDF(robot_path, [0, 0, 0.5], useFixedBase=False)

        # Joints du robot (pattes)
        self.joints = [0,1,3,4,6,7,9,10]

        """
         # Corps du robot
         self.body = -1
        """

        # Nombre d'actions max
        self.max_steps = 200
        self.action_repeat = 2

        self.load_scene()

        self.ACTION_SMOOTHING_ALPHA = 0.4
        self._smoothed_action = np.zeros(9, dtype=np.float32)




    def load_scene(self):
        """Cette méthode à pour objectif de charger la ligne d'arrivée"""
        pass

    def close(self):
        """Ferme proprement la connexion PyBullet."""
        if p.isConnected():
            p.disconnect()


    def reset(self):
        pass


    def step(self, action):
        #self.current_step +=1

        for _ in range(self.action_repeat):
            self._apply_action(action)
            for _ in range(10):
                p.stepSimulation()
                if self.render_mode == "human":
                    time.sleep(1 / 2400)     

    def _apply_action(self, action):
        action = np.asarray(action, dtype=np.float32).reshape(-1)
        action = np.resize(action, 9)
        self._smoothed_action = (
            self.ACTION_SMOOTHING_ALPHA * self._smoothed_action
            + (1.0 - self.ACTION_SMOOTHING_ALPHA) * action
        )
        self._smoothed_action[7] = float(action[7])  # pince : commande directe
        smoothed = self._smoothed_action

        max_velocity = 0.4
        for i, joint in enumerate(self.joints):
            p.setJointMotorControl2(
                self.RobotId,
                joint,
                p.VELOCITY_CONTROL,
                targetVelocity=smoothed[i] * max_velocity,
                force=500
            )






class RecordBestEpisodeCallback:
    pass


class Gui:
    pass

def demo():
    """Démonstration avec actions aléatoires."""
    env = WalkingBot(render_mode="human")
    print("Démonstration du robot quadrupède...")
    print("Fermez la fenêtre ou Ctrl+C pour arrêter")
    
    try:
        for i in range(5000):
            action = env.action_space.sample()
            env.step(action)

    except KeyboardInterrupt:
        print("\nDémonstration interrompue")
    finally:
        env.close()

def train():
    pass

if __name__ == "__main__":
    demo()
