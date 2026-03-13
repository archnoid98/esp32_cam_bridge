from setuptools import find_packages, setup

package_name = 'esp32_cam_bridge'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='archnoid',
    maintainer_email='jarifborno@gmail.com',
    description='ESP32-CAM WebSocket to ROS2 bridge',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'cam_node = esp32_cam_bridge.cam_node:main',
        ],
    },
)