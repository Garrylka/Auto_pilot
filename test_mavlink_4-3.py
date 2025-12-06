'''
  Практика 4.3
'''
import sys
import time
from pymavlink import mavutil


# Константы
TARGET_SYSTEM = 1           # ID дрона
TARGET_COMPONENT = 1        # ID автопилота
GUIDED_MODE = 'GUIDED'      # Название режима полета Guided
LAND_MODE = 'LAND'          # Название режима полета Land
TARGET_TAKEOFF_ALT = 90     # Целевая высота при взлете по умолчанию (в метрах)
TARGET_LAND_ALT = 0         # Целевая высота при посадке по умолчанию (в метрах)
TARGET_DELTA_ALT = 0.2      # Погрешность достижения высоты +- метров
MOVE_DELTA_ALT = 0.25       # Минимальная разница высот в метрах за секунду при которой считаем, что дрон взлетает/садится
TIMEOUT_CMD_ALT = 20        # Время ожидания взлета и посадки по умолчанию в секундах
GET_ALT_DELAY = 1           # Интервал проверки данных высоты в секундах
GET_TELEMETRY_DELAY = 0.1   # Интервал проверки данных телеметрии в секундах
SEND_COMMAND_DELAY = 1      # Задержка после отправки команды дрону в секундах
TARGET_TAKEOFF_DELAY = 10   # Задержка висения дрона на высоте takeoff в секундах

DEF_CONN_ADDR  = 'tcp:127.0.0.1:14550'
HOME_CONN_ADDR = 'tcp:192.168.0.10:14550'


# Подключение к автопилоту
def connect_to_autopilot(conn_addr):
    print(f"Подключаемся к автопилоту по адресу: {conn_addr} ...")

    # Подключение к автопилоту
    master = mavutil.mavlink_connection(conn_addr)

    # Ждем ответа перед отправкой команд
    master.wait_heartbeat()

    print("Подключились, ответ от автопилота получен!")

    return master


# Отправка команд
def send_command(master, cmd, param1 = 0, param7 = 0):
    master.mav.command_long_send(
        master.target_system,
        master.target_component,
        cmd,
        0,
        param1, 0, 0, 0, 0, 0, param7)

    return master.recv_match(type = 'COMMAND_ACK', blocking = True, timeout = 5)


# Команда ARM
def send_cmd_arm(master):
    print("Отправляем команду ARM")

    # master.arducopter_arm() or:
    #master.mav.command_long_send(
    #    master.target_system,
    #    master.target_component,
    #    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
    #    0,
    #    1, 0, 0, 0, 0, 0, 0)

    ack = send_command(master, mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, param1 = 1)
    print(ack)

    print("Ожидаем выполнения ARM")
    master.motors_armed_wait()
    print('Armed!')


# Команда DISARM
def send_cmd_disarm(master):
    print("Отправляем команду DISARM")

    # master.arducopter_disarm() or:
    #master.mav.command_long_send(
    #    master.target_system,
    #    master.target_component,
    #    mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
    #    0,
    #    0, 0, 0, 0, 0, 0, 0)

    ack = send_command(master, mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, param1 = 0)
    print(ack)

    print("Ожидаем выполнения DISARM")
    master.motors_disarmed_wait()
    print('Disarmed!')


# Команда взлета TAKEOFF на alt метров.
def send_cmd_takeoff(master, alt = TARGET_TAKEOFF_ALT):
    print("Отправляем команду TAKEOFF")

    # Сначала требуется переход в GUIDED режим полета.
    # Но в этом примере программы мы уже перешли в GUIDED режим в основной программе перед ARM.
    #mode_id = master.mode_mapping()[GUIDED_MODE]
    #mavutil.mavfile.set_mode(master, mode_id, 0, 0) or:
    #master.mav.command_long_send(
    #    master.target_system,
    #    master.target_component,
    #    mavutil.mavlink.MAV_CMD_NAV_TAKEOFF,
    #    0,
    #    0, 0, 0, 0, 0, 0, alt)

    ack = send_command(master, mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, param7 = alt)
    print(ack)


# Команда посадки LAND
def send_cmd_land(master):
    print("Отправляем команду LAND")

    # Можно и так:
    #mode_id = master.mode_mapping()[LAND_MODE]
    #mavutil.mavfile.set_mode(master, mode_id, 0, 0)

    ack = send_command(master, mavutil.mavlink.MAV_CMD_NAV_LAND)
    print(ack)


# Переключение режима полета
def set_mode(master, mode = GUIDED_MODE):
    print(f'Устанавливаем режим полета {mode}')
    # Проверка доступности выбранного режима
    if mode not in master.mode_mapping():
        print(f'Неизвестный режим: {mode}')
        print('Попробуйте режим из списка доступных:', list(master.mode_mapping().keys()))
        sys.exit(1)

    print('Доступные режимы полета:', list(master.mode_mapping().keys()))

    # Получаем ID выбранного режима
    mode_id = master.mode_mapping()[mode]
    print(f'ID выбранного режима {mode}: {mode_id}')

    # Установка режима полета (полно способов нашел)
    # master.mav.command_long_send(
    #    master.target_system,
    #    master.target_component,
    #    mavutil.mavlink.MAV_CMD_DO_SET_MODE, 0,
    #    0, mode_id, 0, 0, 0, 0, 0) or:
    # master.set_mode(mode_id) or:
    # mavutil.mavfile.set_mode(master, mode_id, 0, 0) or:
    master.mav.set_mode_send(
        master.target_system,
        mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
        mode_id)


# Получаем высоту дрона из данных телеметрии в целых метрах
def get_relative_alt(master):
    altitude = 0
    msg = master.recv_match(type='GLOBAL_POSITION_INT', blocking=True, timeout=1)
    if msg:
        #print(msg)  # для проверки, что все сообщения регулярно приходят
        altitude = msg.relative_alt / 1000
        print(altitude)
    return altitude


def get_local_z(master):
    z = 0
    msg = master.recv_match(type = 'LOCAL_POSITION_NED', blocking = True, timeout = 1)
    if msg:
        z = round(msg.z)
        print(msg.z)
    return z


# Ожидание окончания взлета и посадки
def wait_target_alt(master, target_alt, target_delta_alt = TARGET_DELTA_ALT,
                    move_delta_alt = MOVE_DELTA_ALT, timeout = TIMEOUT_CMD_ALT):
    prev_alt = get_relative_alt(master)
    prev_time = time.time()
    while prev_time + timeout > time.time():
        time.sleep(GET_ALT_DELAY)
        #wait_with_telemetry(master, GET_ALT_DELAY)
        curr_alt = get_relative_alt(master)
        if target_alt - target_delta_alt <= curr_alt <= target_alt + target_delta_alt:
            break
        if abs(curr_alt - prev_alt) >= move_delta_alt:
            prev_time = time.time()  # сдвигаем timeout, даем шанс достичь целевой высоты при низкой скорости Vz
        prev_alt = curr_alt


# Ожидание в программе с приемом телеметрии с дрона вместо time.sleep().
# При использовании time.sleep() в миссии, складывается впечатление,
# что как будто сообщения телеметрии накапливаются где-то в каком-то буфере,
# и когда мы пытаемся их получить, то нам приходят сначала самые ранние сообщения, а потом уже текущие!
def wait_with_telemetry(master, delay):
    prev_time = time.time()
    while prev_time + delay > time.time():
        master.recv_match(type = 'GLOBAL_POSITION_INT', blocking = True, timeout = 1)
        time.sleep(GET_TELEMETRY_DELAY)


# Процедура-конструктор миссии
def simple_mission(conn_addr = DEF_CONN_ADDR):

    # Подключаемся к дрону
    master = connect_to_autopilot(conn_addr)

    # Установка режима полета, DEF = GUIDED
    set_mode(master)
    #time.sleep(SEND_COMMAND_DELAY)
    wait_with_telemetry(master, SEND_COMMAND_DELAY)

    # ARM
    send_cmd_arm(master)
    #time.sleep(SEND_COMMAND_DELAY)
    wait_with_telemetry(master, SEND_COMMAND_DELAY)

    alt = get_relative_alt(master)
    print(f"Сейчас высота {alt} метров")

    # TAKEOFF
    send_cmd_takeoff(master)
    wait_target_alt(master, TARGET_TAKEOFF_ALT)

    alt = get_relative_alt(master)
    print(f"Поднялись на высоту {alt} метров")

    # Висим на заданной высоте полета 30 сек
    print(f"Висим на заданной высоте полета {TARGET_TAKEOFF_DELAY} сек")
    #time.sleep(TARGET_TAKEOFF_DELAY)
    wait_with_telemetry(master, TARGET_TAKEOFF_DELAY)

    # LAND
    send_cmd_land(master)
    wait_target_alt(master, TARGET_LAND_ALT)

    alt = get_relative_alt(master)
    print(f"Сейчас высота {alt} метров")

    # Режим LAND должен выполнять автоматически DISARM
    # DISARM
    send_cmd_disarm(master)


if __name__ == '__main__':
    simple_mission(HOME_CONN_ADDR)

