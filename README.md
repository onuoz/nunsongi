# 눈송이 마을

브라우저에서 바로 들어가 같이 노는 3D 크리스마스 마을이에요. 뽀득뽀득 눈을 밟고, 눈싸움하고, 눈사람을 만들고, 스케이트를 타요.

https://onuoz.github.io/nunsongi/

## 조작

| 하고 싶은 것 | 컴퓨터 | 휴대폰 |
| --- | --- | --- |
| 걷기 | WASD, 방향키, 바닥을 마우스로 꾹 누르기 | 왼쪽 동그라미 |
| 뛰기 | Shift | 동그라미를 끝까지 밀기 |
| 눈 던지기 | Space, 또는 상대를 클릭 | 던지기 버튼 |
| 눈사람 | E로 굴리고 E로 쌓기 | 눈사람 버튼 |
| 점프, 빙판에서 회전 | C | 점프 버튼 |
| 인사 | F | 인사 버튼 |
| 시점 돌리기 | 화면 끌기, Q와 R, 두 손가락 옆으로 밀기 | 화면 끌기 |
| 시점 거리 | V, 휠 | 시점 버튼, 두 손가락 벌리기 |

## 파일

- `index.html` 마을, 조작, 실시간 접속
- `avatar-4.js`, `kid-3.js` 캐릭터 뼈대와 질감, 조각한 모양
- `santa.js` 산타 썰매와 순록
- `snow-6.mp3` 눈 밟는 소리와 산타 방울 소리 모음
- `supabase.js` Supabase 클라이언트 2.121.0 (MIT)
- `tools/` 캐릭터, 산타, 눈 소리를 만드는 스크립트

## 실시간 접속

Supabase Realtime의 broadcast와 presence만 쓰고, 데이터베이스에는 아무것도 저장하지 않아요. 마을 하나에 6명까지 들어가고 다 차면 다음 마을로 들어가요. 똑바로 걷는 동안에는 보내지 않고, 혼자 있을 때도 보내지 않아요.

## 소리 출처

- 눈 밟는 소리는 실제 눈 녹음에서 알갱이 소리만 남겨 작고 가볍게 다듬은 거예요. Ryding의 Footsteps in hard snow (https://freesound.org/people/Ryding/sounds/94337/, CC0)와 Kenney Impact Sounds (https://kenney.nl/assets/impact-sounds, CC0)를 썼어요.
- 산타가 지나갈 때 나오는 썰매 방울과 첼레스타는 MuseScore General 음원(MIT)으로 연주했어요. 곡은 징글벨(1857)이에요.
- 스케이트 소리와 오르골은 직접 합성했어요.
