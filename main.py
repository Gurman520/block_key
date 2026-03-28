import base64
import io
import threading
import pystray
from pynput.keyboard import Listener
from PIL import Image
import tkinter as tk
from tkinter import messagebox


# Глобальный флаг состояния блокировки
blocked = False
# Слушатель клавиатуры
listener = Listener(suppress=False)

icon_data = """
        AAABAAEAAAAAAAEAIAB/DwAAFgAAAIlQTkcNChoKAAAADUlIRFIAAAEAAAABAAgGAAAAXHKoZgAAAAFvck5UAc+id5oAAA85SURBVHja7Z17sNVVFccXcFV8YKAoim8ZEXEQQw1UfD9SqRAwH6mTNo4VPkCnfExpaWk+EVMG0a44imaYiqM0OZqTaY6SKPgaMUwsUVIQFJSHAq3l/uHcKLjrd++69/7O5vOZ+f53z9l3r3P255zz++2HCAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAVRigua6RjNKcqamjXAB5MVyz0pHHNR0pF0BenO0UwB8061MugLw4zymASZr1KBdAXvzEKYB7NR0oF0BeXOkUQD2lAsiPMU4B3ECpAPKiveYepwAupVwAeWG39R51CmA45QLIi801LzgG/2ea4ygXQF7srJnlEMBCzQGUCyAv9td85BDAbM2ulAsgL07WLHcIYJqmK+UCyIsrxHcB8CFhGjBAVmygecQpgKspF0Be7Kh50zH47SfCKZQLIC+O1Sx1CGCuph/lAsiLm5xf/6doNqNcAPmwjeZVpwDGUC6AvPiupNl9jQ3+ZZrjKRdAPmyqecz56T9T0sVCAMiE72iWOAVwu7AJCEBWv/2nOAf/Ys1gSgaQB7al9/XOwW95Rrj6D5AN39Mscg7+FZpzKBlAHgzVzCnx6T9dsy1lA6htbMuvUzXvlRj8y/n0B6h9ttT8Unzr/RvmSWHpL0DNsrFmiOYvxW/5MoN/vuYYSghQe2ylOUkzWfNJyYHfcNkv9/0BagC7rWcX6gZJur1nF+6WNXHgW/6o2YKyAlQP+1TurOmpOVpzoWai5nVJE3ZWNjMmjz6UGaDtaKfZUNLFu900h2pOl3Qh77eaZzXvBA341ef7H0j5AVoHO2HXrrL30hxWDPLLNOMlLdJ5RdJtO/sdvyJ4sK+eGYVoAKCFPtVtOq3tqGPbav1K0jHb0zTvttIgX1Oe0wzgJQKI/4TfpRjw4zR/k7St1udtNND/3xr/uzU9eKkA4uguaantvZq3KzTgG+YtSbP8NuHlAojBrsxfIulK+mcVHPSrJvjUa/bg5QKIYXtJR2bPrOigX7Wjr33dP6T4aQIAzWSD4qv+ixUd9LbVt91JuFbSRT5O9AEI/NS3C3ufVmzQfyzpzsItmmHF9QgACKS/5ukKDHbbz8/mCdjdhTs1IyVN5LEJRO14mQDiOUrzRisOcruYaMt47W7C85IO5xytOVfS3P/ekuYXtOelAWhZbHnsP1tgkNsEINui61/FIJ+kuVFzvuY4zb6S7tVvxu94gLbBvlr/I2jA2xx+O4zTVt2N0pyhOVjSpCEGOUDFsPv7U5s56OdpnpA0199+RuwoacEPAFSYTpJm9DVl0Nueei9pLpd04ZBZdwA1xghp2qy+lyVNtd2GEgLUJn01s0oOfLuYZxfwdqJ8ALWLTZetLzn4Z2tOE6baAtQ8Nmd+fonBb/fpB1E2gNrHbsPdLeUW2gylbAB5MKAY1N6Zej+mZAD5UObkXJuauyklA8gD21//Nefg/0BzACUDyIcTxH+oxq3C6TkA2WAr6ry3/j7UDKRkAPmwteZVpwAeFubyA2TF4eI7TNOW736fcgHkxcXOT387yKM35QLIB5u+e59TAI9qNqJkAPlgx2FPdwrgCsoFkBd7Srqv75n5dxzlAsiLweK7/2+S6Eu5APJipPPrvx200Y1yAeTFKKcAbCPPjpQLymIHNdRJutpMqhUb0L9zCuAOScuFqVu1UicVOwzFtne2jSBP11ypGa+5X9Ke7w+RSsVm9c1xCmAmr2HlMqkYW7dLukNzmmYfTZfWHvR2WOR+mqs0UyTtKLNCqntiLCE5xnZjtrUazxZC6C8tfNaCrQg7WNL20fN4AQip3NHoEyQt3Q4/Qs1Oib2BgU9I5WO3cO2o9LCt2g8qvmZQXEJqJ3ay8/7NHfzHSzrMkYISUnt5SzOkqYP/JPFNGyWEVDd256f0tO6vS1oOSgEJqf3Yt/hDvYN/V0mHPVI4QvKJnfzco7HBb9s/3UmxCMkytxXzeNZ60e/TJjyxTQZ6UnOzpB1nRko6cZYQEpORxdgao3lKs6AJ49QOdR28psHfpRjEZQf+uOJ2QyeWQgC0CnZIy4GSdnf+qOSYfUzWcMiLffovLfFEtrPst4Q94wHaClscNEzzeolxu1hz7OpPZL8LJpZ4EttWam/qD1AJBoh/q3fL3YU8vqSv+Cf82H3Fw6g5QKU4SvzzdmZpdmn44LMk7QPnefDPqTVA5bB9Aq5yjmEb6yc0fPAE5wNtnXgPag1QSXoVn+6esXx1wwe+6HzQb6QFlhoCQAh2Qf4u51ieJGmXoS943/EA2/TjDGoMUGnOcgrAVvh+ZdWDljgeYBOEDqe+AJVmkPhu59tdgy93fvZs6WUTDvajvgCVxvbvWOQYz29Ig01DVjoFMID6AlSaA50C+DsCAEAACAAAASAAAASAAAAQAAIAQAAIAAABIAAABIAAABBAU+mj+YakqYrNjT3PXuI7KtnmOx8Z2Latu97M2ee+wX3e09nnLsX/GdWubRPf2dGu/W/9gvvcx1nrrpqjA9s9QtawddZq2OK4fYL7vHuOArhJ0ommSwNiz2Nn3a/naNfekLaJybKgtu18xIHOwXBbcJ/Hi281pk3ZnhvUrtXNFot5doCyXWbuCezz55I2wfRwWPEejerzbKd8bDetB4v/NarP1+cogLESu8XxA04B2DeFDwPbXVQU2SOA8cF9nuAUgG3SujCw3QXFp5xHAPcF93mc8/1ln9iLA9u13XX2cArgkeA+34gAqiuAhW0ogLtqQAATEUCzMxoBIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAWlEAtwQX6UGnAGwnm/mB7X5SQgB3BPe5zIYgiwLb/UiqvyGIbfu2JLDduSUEMDm4z1luCHJ1YdX3AmLPU1+84RrD9uV7XdK2YM1t157jTWcd2hUmj+zzzU4B2GCdGdjnGZL2I2yMDppbg/t8jfP9Zafizgrssx2f3dvR7vrFN7PIPv8iRwFsVRR0t4DY82wrvg0yO2p6BrVr2VWzkbPP3YP73N3Z7kbF/xnZ5w2d0tsmuM9bO/u8saZXYJ97Fp/unj5vF9znbjkKAABaHgQAgAAQAAACQAAACAABACAABACAABAAAAJAAAAIoLUEYNN2N6xIbIKHZxJRu+JvI9uuc9arLqM+d1gH+9ycrJejAEZontA81sb5k6RFOps7/mc7Hnps8ZiIth/XDHXWa3Dx91F9Hie+467taPH6wD5bBjn7fEJgu/Zes5OFN3G0u6XmzuA+N+f/Hp6jAMZJ7IKJ5sTmyXum1ZokpgW3fZ6zXucEt/uKpqujXZuyPSO47R84+3xRcLtTNZ0d7e4gaR1BVd6fN+UogLEVKvCMEgKYGtz2CGe9zgpud7rzW48J4LXgts909vmC4HanOAWwvaRFXlV5f45GAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAmBHoDULYFpw2+wItGbYESjl1zkKYIjmWs1VbRw7bvpH4tsfz07ZPbd4TETbdkT6QGe99i3+PqrPI8V3qnEnzfmBfbb0d/b5oMB27XnOFt+pxp2Lbx/XVOT9+c0cBQAALQ8CAEAACAAAASAAAASAAAAQAAIAQAAIAAABIAAABIAAABBAiwtgL82JmuMDYs+zv6a9o1077fbYoHYtdrrvFs4+fy2wz+ti7LTgvZ217qYZFtiunc7c2dGuvQcPKB4T1fZXcxTAmOJ5Pg+IPc994jtH3cTzgWZ5UNsLihe8MezM+frAPq+LsdqNdb6/DtcsDGrX3itzNH0c7W6geSj4vT0qRwFErwZ8oIQAPgxsd1FRZI8Axkt1FpjUasY5319HaBYHtmsfGns4BfBIcJ9vRADVFcBCBIAAWlgAoxEAAiAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACAABIAAEgAAQAAJAAAgAASAABIAAEAACQAAIAAEgAASAABAAAkAACKAVBXBLcJEedArAtpRaENjuJyUEcAcDuNm51fn+OlKzNLDdeSUEMDm4z1luCHKF5h1JxzA3N+8Unwx1jnZtW6fpmrcD2rXneE3SXn8eAVwX2Od1MVa7K53vL9umbUbg6/yippej3fU1twe/t3+WowDsbPqdA9OtGGQeQ+8Y2K49V0dnn7cI7vO6mK7OWtsx4DsFtrtDMbg9ot8quM+b5ygAAGh5EAAAAkAAAAgAAQAgAAQAgAAQAAACQAAACAABACAABACwjgtgueMBH0s6khsAqsshktarNDaebdp091UP+tTxgCWaY6gvQKUZolnmGM8vS5qq/gWznT8DRlBfgEpzoXMsP6XptOpBzzgf9HvxLZAAgNbHFqk97BzL92o6rHqgd7OOf0taXw8A1WM/zVznWL604QNPEf9uKvV8CwCo5Kf/BOcYtrH+X9fzeki6KujdEecM6g1QKYaX+BB/VRrcATDaS7k9++ZoTqTmAG2ObUhyqqQ9DMtsOfY/m+kcKmmyT5k9034qDW4lAECrYrtiXaaZX2Lc2ga5A9f0G2KilNu80CYQPVN8/egt6bZCXfGNghASGxtbm2p215yjeU6zouSYvWtt1/BsY8X3pfwupvZPvKt5WtKtwgmEkPDcr/mr5r0mDPyVxeP6r+0rhVnmcmErakJyy/LiJ3uj2C6skykYIVnFztHo4r24YL/np1I0QrKIXSvoWfYKo/1WeIniEVLTeUHTr6m3GfoVF/YoJCG1lz+L73iztWInpNghl0soKCE1EVveb2cqbhs14cCOXTpNM43iElLZrCiu3Z0s/uPrSrGd5gJJBycuo+CEVCJ2KvLzmvOlwTZfLYkdhvhtzW2FDOYhBEJaLTbW5hYX+OyU7GGaLdtiLrJNHLK1AHtphhZTgi/WXEIICc9Fmh9K2varXzFnp50AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABAi/Mf7ioDvotGHPUAAAAASUVORK5CYII=
        """

# Убираем лишние пробелы и переводы строк
icon_data = "".join(icon_data.strip().split())

# Декодируем base64 и загружаем изображение
icon_bytes = base64.b64decode(icon_data)
icon_image = Image.open(io.BytesIO(icon_bytes))


def on_press(key):
    """Обработчик нажатия клавиши. Возвращает False, чтобы заблокировать событие."""
    return not blocked  # если блокировка включена, возвращаем False (событие подавляется)

def set_blocked(state):
    global blocked, listener
    if state is True:
        # Выключаем клавиатуру
        listener.stop()
        listener = Listener(suppress=True)
        listener.start()
        blocked = True
    else:
        # Включаем клавиатуру
        listener.stop()
        listener = Listener(suppress=False)
        listener.start()
        blocked = False

def on_quit(icon, item):
    """Выход из программы."""
    global blocked, listener
    if blocked is False:
        listener.stop()
        icon.stop()

def show_about():
    """Показ диалогового окна"""
    message = (
        "KeyBlocker v1.0\n\n"
        "Программа для блокировки клавиатуры.\n"
        "Работает в системном трее.\n\n"
        "Разработчик: Sulima Roman\n"
        "GitHub: https://github.com/Gurman520\n"
        "Лицензия: MIT"
    )

    def dialog():
        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo("О программе", message)
        root.destroy()
    threading.Thread(target=dialog, daemon=True).start()

def toggle_blocked(icon, item):
    """Переключает состояние блокировки."""
    new_state = not blocked
    set_blocked(new_state)
    # Меняем текст пункта меню (галочка при включении)
    icon.menu = create_menu()
    icon.update_menu()

def create_menu():
    """Создаёт и возвращает меню для иконки."""
    return pystray.Menu(
        pystray.MenuItem(
            "Блокировка клавиатуры",
            toggle_blocked,
            checked=lambda item: blocked
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("О программе", show_about),
        pystray.MenuItem("Выход", on_quit)
    )

# Создаём иконку с загруженным изображением и меню
icon = pystray.Icon(
    "keyblocker",
    icon_image,
    title="KeyBlocker",
    menu=create_menu()
)


# Запускаем иконку в трее
icon.run()
