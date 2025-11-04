# SVG -> Turtle 동작 원리
이 코드는 SVG 파일의 Path 데이터를 분석하여, 로봇 또는 터틀 객체가 실제로 이동할 수 있는 직선 명령으로 변환합니다.

turtle의 시작위치는 오른쪽(동쪽)을 바라보게 두면 됩니다.
이 코드는 총 4단계로 동작합니다.
1. svg2paths로 현재 폴더 내의 Mouse.svg 파일 내의 path를 모두 파싱하여 가져옵니다.
2. get_largest_closed_path로 파싱한 path중 닫힌 path에서 가장 면적이 큰 path를 골라냅니다.
3. 가장 면적이 큰 path를 conver_path_line에서 path의 segment를 모두 순회하면서 commands에 좌표와 명령을 저장합니다. 이때 곡선(CubicBeizer, QudraticBezier, Arc)은 segment의 갯수의 L 명령으로 분할합니다. 이 과정에서 모든 명령이 M 또는 L로 근사됩니다.

4. 분할한 명령의 좌표값만 추출합니다. 이후 좌표간 차이가 tolerance내에 있는 좌표는 하나로 합치고 calculate_angle(), calculate_distance() 함수를 사용하여 각 점 간 회전 거리와 이동 거리를 계산하고 이에 따라 turtle를 이동시킵니다.
