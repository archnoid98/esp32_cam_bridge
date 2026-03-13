#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge
import cv2
import numpy as np
import websocket
import threading

class ESP32CamNode(Node):
    def __init__(self):
        super().__init__('esp32_cam_node')

        self.declare_parameter('esp32_ip', '192.168.68.126') # <<<<<<<<<<<<<<<<<<<<<<<<-----------------------------------------
        esp32_ip = self.get_parameter('esp32_ip').get_parameter_value().string_value

        self.publisher = self.create_publisher(Image, '/camera/image_raw', 10)
        self.compressed_pub = self.create_publisher(CompressedImage, '/camera/image_raw/compressed', 10)
        self.bridge = CvBridge()
        self.ws_url = f"ws://{esp32_ip}:81"

        self.get_logger().info(f"Connecting to ESP32-CAM at {self.ws_url}")

        self.ws_thread = threading.Thread(target=self.ws_connect, daemon=True)
        self.ws_thread.start()

    def ws_connect(self):
        while rclpy.ok():
            try:
                ws = websocket.WebSocket()
                ws.connect(self.ws_url)
                self.get_logger().info("Connected to ESP32-CAM!")

                while rclpy.ok():
                    data = ws.recv()
                    if isinstance(data, bytes) and len(data) > 0:
                        now = self.get_clock().now().to_msg()

                        # Publish compressed image (raw JPEG from ESP32)
                        comp_msg = CompressedImage()
                        comp_msg.header.stamp = now
                        comp_msg.header.frame_id = 'camera_link_optical'
                        comp_msg.format = 'jpeg'
                        comp_msg.data = data
                        self.compressed_pub.publish(comp_msg)

                        # Decode and publish raw image
                        np_arr = np.frombuffer(data, np.uint8)
                        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

                        if frame is not None:
                            msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
                            msg.header.stamp = now
                            msg.header.frame_id = 'camera_link_optical'
                            self.publisher.publish(msg)

            except Exception as e:
                self.get_logger().warn(f"Connection failed: {e}. Retrying in 2s...")
                import time
                time.sleep(2)

def main(args=None):
    rclpy.init(args=args)
    node = ESP32CamNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()