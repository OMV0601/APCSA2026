from config import SMOOTHING_ALPHA


class EMAFilter:
    def __init__(self, alpha=SMOOTHING_ALPHA):
        self._alpha = alpha
        self._value = None

    def update(self, raw):
        if self._value is None:
            self._value = raw
        else:
            self._value = self._alpha * raw + (1 - self._alpha) * self._value
        return self._value

    def reset(self):
        self._value = None

    @property
    def value(self):
        return self._value
