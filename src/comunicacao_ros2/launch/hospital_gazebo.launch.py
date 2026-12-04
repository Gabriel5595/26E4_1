import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pacote_gazebo = get_package_share_directory('gazebo_ros')
    pacote_comunicacao = get_package_share_directory('comunicacao_ros2')

    # gzserver e gzclient com mundo vazio (gui:=false abre somente o gzserver)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pacote_gazebo, 'launch', 'gazebo.launch.py')
        )
    )

    # O parametro robot_description recebe o texto do URDF, nao o caminho
    caminho_urdf = os.path.join(pacote_comunicacao, 'urdf', 'robo_hospitalar.urdf')
    with open(caminho_urdf, 'r') as arquivo_urdf:
        descricao_robo = arquivo_urdf.read()

    publicador_estado_robo = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': descricao_robo}],
    )

    # Cria o robo dentro do Gazebo a partir do topico robot_description
    inserir_robo = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'robo_hospitalar'],
        output='screen',
    )

    monitor_transporte = Node(
        package='comunicacao_ros2',
        executable='monitor_transporte',
        name='monitor_transporte',
        output='screen',
        parameters=[{'temperatura_limite': 27.0}],
    )

    # Mostra os alertas no mesmo terminal do launch
    eco_alertas = ExecuteProcess(
        cmd=['ros2', 'topic', 'echo', '/alertas', 'std_msgs/msg/String'],
        output='screen',
    )

    return LaunchDescription([
        gazebo,
        publicador_estado_robo,
        inserir_robo,
        monitor_transporte,
        eco_alertas,
    ])