<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Ramez Alhinn, AI engineer. A LiDAR beam reveals the name as a point cloud while a car and a pedestrian are tracked below it. An agent asks: job's done, may I ship it? Yes. Shipped, with permission.">
</picture>

### I build AI agents that do the work, then ask before they ship it.

They live inside the tools engineers and project managers already use. I learned that caution in automotive software, writing C++ simulation and ADAS tests, where nobody ships on trust.

- **Now, BMW Group:** agentic AI that helps automate the creation of engineering designs
- **Before, Magna Electronics:** AI agents that help project managers and ask before they change anything
- **Before that:** a C++ simulation framework that runs on both ROS 2 and ADTF (bachelor thesis, grade 1.3)
- **Alongside:** M.Eng. in AI Engineering of Autonomous Systems at Technische Hochschule Ingolstadt

## Things you can watch run

<table>
  <tr>
    <td width="46%"><a href="https://github.com/RamezAlhinn/uni-co"><img src="assets/uni-co.gif" width="100%" alt="Uni-Co answering a question about this semester's Moodle courses"></a></td>
    <td><b><a href="https://github.com/RamezAlhinn/uni-co">Uni-Co</a></b><br>A study assistant that logs into the university's real systems. A LangGraph supervisor routes each request to one of four specialist agents, and nothing is sent until the student approves it. Two people, 48 hours, TUM.ai Makeathon 2026.<br><br><code>LangGraph</code> <code>AWS Bedrock</code> <code>FastAPI</code> <code>Playwright</code></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/RamezAlhinn/Decision-Making-Agents"><img src="https://raw.githubusercontent.com/RamezAlhinn/Decision-Making-Agents/main/project_b/solution.gif" width="70%" alt="DQN agent crossing a continuous maze"></a></td>
    <td><b><a href="https://github.com/RamezAlhinn/Decision-Making-Agents">Decision-Making-Agents</a></b><br>A DQN that crosses a continuous maze. The first version never reached the goal once. The final one gets there in 50 of 50 test runs, on the shortest route, and the README documents every failure in between.<br><br><code>PyTorch</code> <code>Reinforcement learning</code></td>
  </tr>
  <tr>
    <td align="center"><a href="https://github.com/RamezAlhinn/Micronavigator"><img src="https://raw.githubusercontent.com/RamezAlhinn/Micronavigator/main/docs/media/maze_navigation.gif" width="85%" alt="Robot following its planned path through a maze"></a></td>
    <td><b><a href="https://github.com/RamezAlhinn/Micronavigator">Micronavigator</a></b><br>A* search guided by a potential field, so the robot heads for the goal and keeps its distance from walls. It plans this maze in about 50 ms, 2% longer than the shortest possible route.<br><br><code>Python</code> <code>Path planning</code></td>
  </tr>
</table>

## More to read

- **[AI-Based-Data-Fusion](https://github.com/RamezAlhinn/AI-Based-Data-Fusion):** camera–LiDAR fusion in ROS 2 with 3D detection and tracking, built by a team of four. Includes the learned detector we tried first and why we dropped it.
- **[Autonomous-RC](https://github.com/RamezAlhinn/Autonomous-RC):** a physical RC car driven through ROS 2. A C++ hardware interface, adapted from the official ros2_control CarlikeBot example, talks to two Arduino boards for steering, throttle and wheel encoders.
- **[AI-ThreatDetection](https://github.com/RamezAlhinn/AI-ThreatDetection):** a proof of concept in which an LLM classifies security log lines and explains each verdict, with a rule-based mode for offline use.

**Toolbox:** Python, C++17/20, TypeScript, LangGraph, MCP, RAG, PyTorch, FastAPI, ROS 2, ADTF, Docker, Azure AI Foundry, AWS Bedrock

**Say hello:** [ramezalhinn0@gmail.com](mailto:ramezalhinn0@gmail.com) · [LinkedIn](https://www.linkedin.com/in/ramezalhinn) · [ramezalhinn.com](https://ramezalhinn.com/)

<sub>The banner is one SVG with no scripts, drawn by <a href="tools/make_banner.py">make_banner.py</a>.</sub>
