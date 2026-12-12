"""Integration test: launch command_node, publish input, check command."""
import time
import unittest

import launch
import launch_ros.actions
import launch_testing
import launch_testing.actions
import launch_testing.asserts
import pytest
import rclpy

from std_msgs.msg import Float64


@pytest.mark.launch_test
def generate_test_description():
    node = launch_ros.actions.Node(
        package='signal_demo',
        executable='command_node',
        parameters=[{'gain': 1.5, 'deadzone': 0.05}],
    )
    return launch.LaunchDescription([
        node,
        launch_testing.actions.ReadyToTest(),
    ])


class TestCommandNode(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        rclpy.init()

    @classmethod
    def tearDownClass(cls):
        rclpy.shutdown()

    def setUp(self):
        self.node = rclpy.create_node('test_harness')
        self.received = []
        self.pub = self.node.create_publisher(Float64, 'input', 10)
        self.sub = self.node.create_subscription(
            Float64, 'command', lambda msg: self.received.append(msg.data), 10)

    def tearDown(self):
        self.node.destroy_node()

    def send_and_wait(self, value, timeout=5.0):
        """Publish value until a command arrives or the timeout expires."""
        self.received.clear()
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            self.pub.publish(Float64(data=value))
            rclpy.spin_once(self.node, timeout_sec=0.1)
            if self.received:
                return self.received[-1]
        self.fail(f'no /command within {timeout}s for input {value}')

    def test_scaled_output(self):
        self.assertAlmostEqual(self.send_and_wait(0.5), 0.75)

    def test_deadzone(self):
        self.assertEqual(self.send_and_wait(0.03), 0.0)

    def test_saturation(self):
        self.assertEqual(self.send_and_wait(5.0), 1.0)

    @launch_testing.post_shutdown_test()
    class TestShutdown(unittest.TestCase):

        def test_exit_code(self, proc_info):
            launch_testing.asserts.assertExitCodes(proc_info)
