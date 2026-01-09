import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'robot_nav2'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # launchフォルダ内のすべてのファイルをインストール
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # configフォルダ内のすべてのファイルをインストール
        (os.path.join('share', package_name, 'config'), glob('config/*')),
        # mapsフォルダ内のすべてのファイルをインストール
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
        # worldsフォルダ内のすべてのファイルをインストール
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*')),
        (os.path.join('share', package_name, 'models','robot'), glob('models/robot/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kouki',
    maintainer_email='kouki-abc-1108@outlook.jp',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'nav_starter = robot_nav2.nav_starter:main'
        ],
    },
)
