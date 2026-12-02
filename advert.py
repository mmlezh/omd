import json
import keyword


class AttributedObject:
    def __init__(self, mapping):
        for key, value in mapping.items():
            name = f'{key}_' if keyword.iskeyword(key) else key
            setattr(self, name, self.convert(value))

    def convert(self, value):
        if isinstance(value, dict):
            return AttributedObject(value)
        if isinstance(value, list):
            return [self.convert(item) for item in value]
        return value


class Advert(AttributedObject):
    def __init__(self, mapping):
        if 'title' not in mapping:
            raise ValueError('Ошибка: у объявления нет заголовка')

        AttributedObject.__init__(self, {'price': 0, **mapping})

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError('Ошибка: цена отрицательная')
        self._price = value

    def __str__(self):
        return f'{self.title} | {self.price} ₽'


class ColorizeMixin:
    def __str__(self):
        return f'\x1b[{self.repr_color_code}m{super().__str__()}\x1b[0m'


class ColoredAdvert(ColorizeMixin, Advert):
    # super().__str__() в миксине вызывает Advert.__str__(), потому что
    # Advert следует за ColorizeMixin в MRO ColoredAdvert.
    repr_color_code = 33


class Text:
    def __init__(self, text):
        self.text = text

    def __str__(self):
        return self.text


class GreenText(ColorizeMixin, Text):
    repr_color_code = 32


def check_examples():
    listing = json.loads('''{
        "title": "Вельш-корги",
        "price": 1000,
        "class": "dogs",
        "location": {"address": "Тишково"},
        "photos": [{"url": "https://example.com/corgi.jpg"}]
    }''')
    ad = Advert(listing)

    assert ad.location.address == 'Тишково'
    assert ad.photos[0].url == 'https://example.com/corgi.jpg'
    assert ad.class_ == 'dogs'
    assert str(ad) == 'Вельш-корги | 1000 ₽'

    free_ad = Advert({'title': 'Учебник'})
    assert free_ad.price == 0
    free_ad.price = 200
    assert free_ad.price == 200
    assert str(free_ad) == 'Учебник | 200 ₽'
    assert ad.price == 1000

    colored_ad = ColoredAdvert(listing)
    assert str(colored_ad) == '\x1b[33mВельш-корги | 1000 ₽\x1b[0m'
    colored_ad.price = 0
    assert str(colored_ad) == '\x1b[33mВельш-корги | 0 ₽\x1b[0m'

    assert str(Text('Готово')) == 'Готово'
    assert str(GreenText('Готово')) == '\x1b[32mГотово\x1b[0m'


def check_errors():
    for invalid_listing in ({}, {'title': 'Книга', 'price': -1}):
        try:
            Advert(invalid_listing)
        except ValueError:
            pass
        else:
            raise AssertionError('Создание: ожидался ValueError')

    ad = Advert({'title': 'Книга', 'price': 250})
    try:
        ad.price = -1
    except ValueError:
        pass
    else:
        raise AssertionError('Изменение цены: ожидался ValueError')
    assert ad.price == 250
    assert str(ad) == 'Книга | 250 ₽'


if __name__ == '__main__':
    check_examples()
    check_errors()
    print('Все хорошо!')
