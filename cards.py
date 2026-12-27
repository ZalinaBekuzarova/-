import random

IMAGE_FILES = [
    "1.png", "2.png", "3.png", "4.png",
    "5.png", "6.png", "7.png", "8.png",
]

BACK_COLORS = ["#3b6ea5"]


class Card:
    def __init__(self, image_id):
        self.image_id = image_id
        self.is_open = False
        self.is_matched = False


class Deck:
    def __init__(self, pairs_count):
        self.pairs_count = pairs_count
        self.cards = []
        self.back_color = BACK_COLORS[0]

    def prepare(self):
        image_ids = list(range(len(IMAGE_FILES)))[:self.pairs_count]
        deck = image_ids + image_ids
        random.shuffle(deck)
        self.cards = [Card(image_id) for image_id in deck]

    def get_image_filename(self, card):
        return IMAGE_FILES[card.image_id]