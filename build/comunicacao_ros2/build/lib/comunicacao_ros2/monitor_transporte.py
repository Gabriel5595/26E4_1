import random

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import Temperature
from std_msgs.msg import Bool, String
from std_srvs.srv import Trigger


class MonitorTransporte(Node):
    def __init__(self):
        super().__init__('monitor_transporte')
        # Parametro que pode ser alterado com o no em execucao
        self.declare_parameter('temperatura_limite', 28.0)
        # O transporte comeca em andamento
        self.ocupado = True
        self.publicador_temperatura = self.create_publisher(Temperature, '/temperatura_ambiente', 10)
        self.publicador_ocupado = self.create_publisher(Bool, '/robo_ocupado', 10)
        self.publicador_alertas = self.create_publisher(String, '/alertas', 10)
        self.servico_entrega = self.create_service(Trigger, '/confirmar_entrega', self.tratar_confirmacao_entrega)
        # Executa a leitura a cada 1 segundo
        self.create_timer(1.0, self.publicar_leituras)
        self.get_logger().info('nó iniciado')

    def publicar_alerta(self, texto):
        alerta = String()
        alerta.data = texto
        self.publicador_alertas.publish(alerta)

    def tratar_confirmacao_entrega(self, requisicao, resposta):
        # Libera o robo e avisa a equipe
        self.ocupado = False
        self.publicar_alerta('Entrega confirmada')
        resposta.success = True
        resposta.message = 'Entrega confirmada'
        self.get_logger().info(resposta.message)
        return resposta

    def publicar_leituras(self):
        leitura = Temperature()
        leitura.temperature = round(random.uniform(18.0, 30.0), 2)
        self.publicador_temperatura.publish(leitura)

        ocupacao = Bool()
        ocupacao.data = self.ocupado
        self.publicador_ocupado.publish(ocupacao)

        # Lido a cada ciclo para que o ros2 param set tenha efeito sem reiniciar
        limite = self.get_parameter('temperatura_limite').value
        self.get_logger().info(f'temperatura={leitura.temperature:.2f} limite={limite:.2f}')
        if leitura.temperature > limite:
            self.publicar_alerta('TEMPERATURA FORA DO PADRAO')
            self.get_logger().warn('TEMPERATURA FORA DO PADRAO')


def main(args=None):
    rclpy.init(args=args)
    no = MonitorTransporte()
    executor = MultiThreadedExecutor()
    executor.add_node(no)
    try:
        executor.spin()
    finally:
        executor.shutdown()
        no.destroy_node()
        rclpy.shutdown()