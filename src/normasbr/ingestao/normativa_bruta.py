from dataclasses import dataclass


@dataclass()
class NormativaBruta:
    """HTML canônico de uma normativa e o caminho ou URL de origem."""

    texto: str
    origem: str
