"""Node that turns /input values into /command values."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

from signal_demo.logic import scale_command


class CommandNode(Node):
    """Subscribe to input, publish scaled command."""

    def __init__(self):
        super().__init__('command_node')
        self.declare_parameter('gain', 1.5)
        self.declare_parameter('deadzone', 0.05)
        self.pub = self.create_publisher(Float64, 'command', 10)
        self.sub = self.create_subscription(Float64, 'input', self.on_input, 10)

    def on_input(self, msg):
        out = Float64()
        out.data = scale_command(
            msg.data,
            gain=self.get_parameter('gain').value,
            deadzone=self.get_parameter('deadzone').value,
        )
        self.pub.publish(out)


def main():
    rclpy.init()
    node = CommandNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
