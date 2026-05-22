import os
from glob import glob
from setuptools import setup

package_name = 'turtle_draw'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # instala os pontos extraidos pela pipeline junto do pacote
        (os.path.join('share', package_name), glob('data/*.json')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Reimar',
    maintainer_email='reimarcoelhoferreirafilho@gmail.com',
    description='Desenha a silhueta de uma imagem no turtlesim a partir do contorno '
                'extraido pela pipeline de visao computacional.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'turtle_controller = turtle_draw.turtle_controller:main',
        ],
    },
)
