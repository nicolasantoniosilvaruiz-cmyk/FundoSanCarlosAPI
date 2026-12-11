#pragma once

#include <stdint.h>

constexpr float mediana(float *valores, uint8_t cantidad) {
  for (uint8_t i = 1; i < cantidad; i++) {
    const float valor = valores[i];
    uint8_t j = i;
    while (j > 0 && valores[j - 1] > valor) {
      valores[j] = valores[j - 1];
      j--;
    }
    valores[j] = valor;
  }
  if (cantidad % 2 == 0) {
    return (valores[cantidad / 2 - 1] + valores[cantidad / 2]) / 2.0f;
  }
  return valores[cantidad / 2];
}

class FiltroNivel {
 public:
  constexpr void reiniciar(float nivel) {
    for (uint8_t i = 0; i < 5; i++) muestras[i] = nivel;
    siguiente = 0;
    suavizado = nivel;
    visible = nivel;
    iniciado = true;
  }

  constexpr float actualizar(float nivel) {
    if (!iniciado) reiniciar(nivel);
    muestras[siguiente] = nivel;
    siguiente = (siguiente + 1) % 5;

    // Usa resultados de instantes distintos para descartar uno o dos saltos.
    float ordenadas[5] = {};
    for (uint8_t i = 0; i < 5; i++) ordenadas[i] = muestras[i];
    const float centro = mediana(ordenadas, 5);

    suavizado += 0.35f * (centro - suavizado);
    // Los extremos se confirman con la mediana antes de mostrar lleno o vacio.
    if (centro == 0.0f || centro == 100.0f) suavizado = centro;
    const float cambio = suavizado - visible;
    if (cambio >= 1.0f || cambio <= -1.0f || suavizado == 0.0f || suavizado == 100.0f) {
      visible = suavizado;
    }
    return visible;
  }

 private:
  float muestras[5] = {};
  float suavizado = 0.0f;
  float visible = 0.0f;
  uint8_t siguiente = 0;
  bool iniciado = false;
};
