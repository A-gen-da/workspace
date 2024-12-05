from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch import LaunchDescription
def generate_launch_description():
    iqr_bringup_path = os.path.join(FilePackageShare(package='iqr_tb4_bringup'), 'launch/bringup.launch.py')
    iqr_bringup = IncludeLaunchDescrNiption(
        PythonLaunchDescriptionSource([iqr_bringup_path], ),
    )
    ld = LaunchDescription()
    ld.add_action(iqr_bringup)

    return ld
