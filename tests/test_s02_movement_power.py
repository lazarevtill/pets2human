import io
import random
import unittest
import zipfile

from experiments import s02_movement_power as power


class MovementPower(unittest.TestCase):
    def test_five_dogs_cannot_reach_five_percent(self):
        self.assertEqual(power.signflip([1] * 5, [1] * 5), 2 / 2 ** 5)
        self.assertEqual(power.signflip([1] * 6, [1] * 6), 2 / 2 ** 6)
        self.assertEqual(power.signflip([1, -1], [1, 1]), 1)

    def test_only_four_dates_are_read(self):
        meta = "ID_dog;Recording_date;Audio_file\n" + "".join(f"{i};d{i:02};s{i}.wav\n" for i in range(9))
        days = [f"d{i:02}" for i in range(9)]
        random.Random(power.SEED).shuffle(days)
        store = io.BytesIO()
        with zipfile.ZipFile(store, "w") as z:  # any other session would raise, because its table is absent
            for day in days[:4]:
                z.writestr(f"a/SecondLayer/s{int(day[1:])}.Table", "tmin\ttmax\ttext\n0\t1\tPant\n1\t2\tHuman\n")
        self.assertEqual(power.explored(meta.encode(), store.getvalue())["Pant"], (4, 4))


if __name__ == "__main__":
    unittest.main()
