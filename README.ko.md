# PHYSICS: 통합 기초 물리학 및 양자 이론 스위트

뉴턴(Newton), 맥스웰(Maxwell), 볼츠만(Boltzmann), 플랑크(Planck), 아인슈타인(Einstein), 슈뢰딩거(Schrodinger), 하이젠베르크(Heisenberg), 디랙(Dirac), 파인만(Feynman)의 핵심 물리학 이론을 대화형 전자책·수치 엔진·벡터 시각화·단위 테스트로 구현한 통합 모노레포입니다.

English documentation: [`README.md`](./README.md)

## 구성 모듈

| 모듈 | 핵심 물리 이론 | 대화형 CLI | 테스트 스위트 |
| :--- | :--- | :--- | :--- |
| **[`Newton/`](./Newton)** | 고전 역학, 만유인력, 케플러 궤도 심플렉틱 적분 | `python3 -m Newton.newton.cli serve` | `Newton/tests` |
| **[`Maxwell/`](./Maxwell)** | 고전 전자기학, 변위 전류, 전자기파 광속 도출 | `python3 -m Maxwell.maxwell.cli serve` | `Maxwell/tests` |
| **[`Boltzmann/`](./Boltzmann)** | 통계 역학, 엔트로피 $S = k_B \ln \Omega$, 맥스웰-볼츠만 분포 | `python3 -m Boltzmann.boltzmann.cli serve` | `Boltzmann/tests` |
| **[`Planck/`](./Planck)** | 작용 양자, 흑체 복사 스펙트럼, 빈 변위 법칙·슈테판-볼츠만 법칙 | `python3 -m Planck.planck.cli serve` | `Planck/tests` |
| **[`Einstein/`](./Einstein)** | 특수·일반 상대성 이론, 로렌츠 불변량, 수성 근일점 세차 | `python3 -m Einstein.einstein.cli serve` | `Einstein/tests` |
| **[`Schrodinger/`](./Schrodinger)** | 파동 역학, 시간 독립/의존 슈뢰딩거 방정식, 양자 우물 고유값 | `python3 -m Schrodinger.schrodinger.cli serve` | `Schrodinger/tests` |
| **[`Heisenberg/`](./Heisenberg)** | 행렬 역학, 정준 교환 관계 $[X, P] = i\hbar$, 불확정성 원리 | `python3 -m Heisenberg.heisenberg.cli serve` | `Heisenberg/tests` |
| **[`Dirac/`](./Dirac)** | 상대론적 양자 역학, 클리포드 대수 감마 행렬, 반물질 분산 관계 | `python3 -m Dirac.dirac.cli serve` | `Dirac/tests` |
| **[`Feynman/`](./Feynman)** | 경로 적분, 최소 작용의 원리, 자유 입자 전파자 | `python3 -m Feynman.feynman.cli serve` | `Feynman/tests` |

## 빠른 시작 및 검증

```bash
git clone https://github.com/omakasekim/PHYSICS.git
cd PHYSICS

# 9개 물리학 스위트(52개 단위 테스트) + CLI + HTML 도서 내보내기 일괄 검증
python3 -W error scripts/verify_all.py
```

## 라이선스

MIT License — 자세한 내용은 [`LICENSE`](./LICENSE)를 참고하세요.
