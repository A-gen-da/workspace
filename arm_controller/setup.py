from setuptools import setup

package_name = 'arm_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='your_name',
    maintainer_email='your_email@example.com',
    description='Arm Controller for PX100 Robot Arm',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'arm_controller = arm_controller.arm_controller:main',
            # 'arm_controller = arm_controller.move_it:main',
        ],
    },
)

