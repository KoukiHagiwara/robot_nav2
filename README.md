## 実行方法
以下の手順でシミュレーションを実行します。

1. シミュレーションの起動
```
$ ros2 launch robot_nav2 simulation.launch.py
```
2. キーボードでロボットを動かす(i:左回転, m:右回転, j:前進, l:後進)
```
$ ros2 run teleop_twist_keyboard teleop_twist_keyboard
```