from svgpathtools import svg2paths, Line, CubicBezier, QuadraticBezier, Arc
import math
from roboid import *

command = []             

turtle = Turtle()
SCALE = 25 # 거리 조절 값 입니다. 클 수록 출력되는 그림이 작아집니다.

# 각도 함수
def calculate_angle(p1, p2):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.atan2(dy, dx)
# 거리 함수
def calculate_distance(p1, p2):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.hypot(dx, dy) / SCALE
# 각도 정규화 함수
def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2 * math.pi
    while angle < -math.pi:
        angle += 2 * math.pi
    return angle
# 두 점이 같은지 tolerance로 비교하여 확인하는 함수
def points_equal(p1, p2, tolerance=0.1):
    return abs(p1[0] - p2[0]) < tolerance and abs(p1[1] - p2[1]) < tolerance
# Path에서 모든 것을 M 또는 L로 변경하는 함수
def convert_path_to_lines(path, bezier_segments=20):
    commands = []
    if not path or len(path) == 0:
        return commands

    start = path[0].start #path 시작은 M 고정
    commands.append({'cmd': 'M', 'coords': [start.real, -start.imag]}) # svgpathtools은 path를 실수부에 x, 허수부에 y를 저장하는 방식입니다.

    for seg in path:
        if isinstance(seg, Line):
            end = seg.end
            commands.append({'cmd': 'L', 'coords': [end.real, -end.imag]})

        elif isinstance(seg, (CubicBezier, QuadraticBezier, Arc)):
            for i in range(1, bezier_segments + 1):
                t = i / bezier_segments
                p = seg.point(t)
                commands.append({'cmd': 'L', 'coords': [p.real, -p.imag]})

    # 닫힌 경로 처리 개선
    if path.isclosed():
        first = commands[0]['coords']
        last = commands[-1]['coords']
        # tolerance를 높여서 미세한 오차 무시
        if not points_equal(first, last, tolerance=1.0):
            commands.append({'cmd': 'L', 'coords': first})

    return commands

#SVG에서 가장 큰 닫힌 Path 찾기
def get_largest_closed_path(svg_file, bezier_segments=20):
    global command
    paths, _ = svg2paths(svg_file)

    largest_area = 0
    largest_path = None

    for path in paths:
        if path.isclosed():
            area = abs(path.area())
            if area > largest_area:
                largest_area = area
                largest_path = path

    command = convert_path_to_lines(largest_path, bezier_segments) if largest_path else []
    return largest_path, largest_area

#command에 따라 터틀 움직임 설정 함수
def generate_movement_commands(angle_threshold=5):
    global command

    # 좌표값만 point에 넣기
    points = []
    for c in command:
        if c['cmd'] in ('M', 'L') and c['coords']:
            points.append(c['coords'])

    if len(points) < 2:
        return

    # 비슷한 점 제거
    cleaned_points = [points[0]]
    for i in range(1, len(points)):
        if not points_equal(points[i], cleaned_points[-1], tolerance=0.3):
            cleaned_points.append(points[i])
    
    #첫 점과 마지막 점이 거의 같으면 마지막 점 제거
    if len(cleaned_points) > 2 and points_equal(cleaned_points[0], cleaned_points[-1], tolerance=0.5):
        cleaned_points = cleaned_points[:-1]
    
    points = cleaned_points

    if len(points) < 2:
        return

    # 초기 방향 계산 및 회전 / 초기에는 터틀이 오른쪽(0도)을 향하고 있다고 가정
    target_dir = calculate_angle(points[0], points[1])
    initial_turn = normalize_angle(target_dir)
    initial_turn_deg = math.degrees(initial_turn)
    
    # 초기 회전 수행
    if abs(initial_turn_deg) > angle_threshold:
        if initial_turn_deg > 0:
            turtle.turn_left(initial_turn_deg)
        else:
            turtle.turn_right(abs(initial_turn_deg))
    
    # 현재 방향 설정
    current_dir = target_dir
    
    # 첫 이동
    dist = calculate_distance(points[0], points[1])
    if dist > 0.005:  # 너무 짧은 이동 무시
        turtle.move_forward(dist)

    # 이후 점들 순회
    for i in range(1, len(points) - 1):
        dist = calculate_distance(points[i], points[i + 1])
        
        # 너무 짧은 이동은 건너뛰기 (오차 누적 방지)
        if dist < 0.01:
            continue
            
        next_dir = calculate_angle(points[i], points[i + 1])
        turn = normalize_angle(next_dir - current_dir)
        turn_deg = math.degrees(turn)
        print(f"From point {i} to {i+1}: turn {turn_deg:.2f} degrees, move {dist:.2f} units")
        if abs(turn_deg) <= angle_threshold:
            # 회전 없이 전진
            turtle.move_forward(dist)
        elif turn_deg > 0:
            # 좌회전 후 전진
            turtle.turn_left(turn_deg)
            turtle.move_forward(dist)
        else:
            # 우회전 후 전진
            turtle.turn_right(abs(turn_deg))
            turtle.move_forward(dist)
        current_dir = next_dir


if __name__ == "__main__":
    svg_file = "Mouse.svg"
    
    get_largest_closed_path(svg_file, bezier_segments=5)

    generate_movement_commands(angle_threshold=1)
