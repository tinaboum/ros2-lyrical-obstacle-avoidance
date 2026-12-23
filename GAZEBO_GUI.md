# Real 3-D Gazebo Jetty GUI in Codespaces

The existing pink dashboards remain available. This optional launcher opens the actual Gazebo application on a virtual Linux display, using noVNC to view it in your browser. It is not another custom 3D webpage.

## One-time installation in your existing Codespace

Stop any existing demo with Ctrl+C. Open a terminal in the repository.

```bash
git pull
source /opt/ros/lyrical/setup.bash
apt-get update
apt-get install -y ros-lyrical-ros-gz xvfb x11-utils openbox x11vnc novnc websockify libgl1-mesa-dri
```

The installation runs inside your remote Linux environment, not on Windows. If you're not root, use sudo before both apt-get commands. This downloads additional packages and consumes Codespaces disk/compute quota.

## Start actual Gazebo

Choose just one mode at a time:

```bash
bash run_gazebo_gui.sh avoid
```
```bash
bash run_gazebo_gui.sh plan
```
```bash
bash run_gazebo_gui.sh ai
```

Wait for the terminal to show the private port instructions and temporary VNC password. In VS Code **Ports**, forward port 6080 manually if needed, confirm visibility **Private**, and open its browser URL. Add `/vnc.html` to its path (for example the forwarded origin followed by `/vnc.html`). Click Connect, then enter the session password printed in the terminal. Wait for Gazebo to load and use the GUI to rotate/zoom the view.

Port 8000 still displays the pink telemetry dashboard (optional). Never forward port 5901 or make 6080/8000 public. The VNC server and proxy bind to loopback; the private Codespaces port and ephemeral VNC password are both intended to restrict access. Stop with Ctrl+C in the terminal launching the session before you switch modes.

## What runs where?

- Xvfb makes a virtual X11 display in the Linux container; Openbox manages windows.
- Gazebo Jetty runs its actual graphical application and physics/sensor systems on that display.
- x11vnc streams that display to noVNC; websockify allows the browser connection over WebSocket.
- ros_gz_bridge translates /scan and /odom to ROS and /cmd_vel back to Gazebo.
- The Python controller still performs the same avoidance, A* following or learned policy as the previous demos. The learned policy is trained on the lightweight synthetic lab; its Gazebo rollout is an additional, unvalidated simulation test, not a guarantee of safety.
- Gazebo's rose robot and obstacles come from gazebo/lab.sdf.

## Troubleshooting

If Gazebo or a process stops, the launcher prints recent logs and their temporary directory. Software rendering in CPU-only Codespaces may be slow or unsupported by the available Mesa/OGRE2 stack. This setup has not yet been runtime-tested on your Codespace. If installation fails or there is a blank/error screen, send the exact terminal output before trying more changes.

The original lightweight demos remain intact. The headless Gazebo script from GAZEBO.md remains available for avoidance and A* (but not the AI mode). See https://gazebosim.org/docs/jetty/gui/ and https://novnc.com/noVNC/ for background.
