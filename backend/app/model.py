# model.py
from U2Net.model import U2NETP

def get_model():
    return U2NETP(3, 1)  # 3 input channels, 1 output (sky)