# 한국은 반도체를 가진 덕분에 AI 시대에 협상력을 갖는가, 아니면 디지털 하청이 되는가?

한국은 HBM 공급 제약이 있는 특정 제품·고객 협상에서는 지렛대를 가질 수 있지만, 이를 AI 가치사슬 전반의 지속적·일방적 협상력으로 일반화하기는 어렵습니다. [1] 반대로 해외 클라우드 이용 비중은 높고 엔비디아의 데이터센터 AI용 GPU 점유율 추정도 92%이지만, 네이버처럼 자체 모델·데이터센터·클라우드를 운영하는 사례가 있어 한국 전체를 ‘디지털 하청’이라고 단정하는 것도 과장입니다. [2][3] 따라서 더 정확한 판단은, 한국이 메모리에서는 제한적 협상력을 보유하면서도 클라우드·AI 가속기 등 핵심 층에서는 해외 의존을 함께 안고 있는 혼합적 위치라는 것입니다. [1][2][4]

## 주장 검증표

### 1. 한국은 AI용 고대역폭메모리(HBM)를 포함한 메모리반도체 공급 역량 때문에 글로벌 AI 가치사슬에서 협상력을 갖고 있다.

**과장** — 한국 기업은 HBM 공급이 소수 3사에 집중된 시장에서 큰 비중을 차지했고, SK하이닉스의 2024년 물량 소진과 HBM의 긴 생산·패키징 제약은 고객과의 공급·가격·증설 협상에서 실질적인 지렛대가 됐다. 그러나 이 지렛대는 고객별 인증을 통과한 특정 세대·제품과 공급계약에 한정된다. 마이크론의 엔비디아 공급 진입, 삼성의 인증·공급 확대 가능성, 메모리의 표준화·가격순환성 때문에 한국이 AI 가치사슬 전반에서 지속적·일방적 협상력을 가진다고 일반화하기는 어렵다.

- 뒷받침: 2023년 HBM 시장에서 SK하이닉스와 삼성전자는 각각 약 47.5%를 차지했고, 마이크론은 약 5%였다. ([trendforce.com](https://www.trendforce.com/news/2024/04/24/news-amid-foundry-overcapacity-competition-for-hbm-intensifies-rapidly/), 2024)
- 뒷받침: HBM3의 공급 병목에는 CoWoS 패키징 제약과 두 분기를 넘는 생산 주기가 포함됐다. ([trendforce.com](https://www.trendforce.com/presscenter/news/20240313-12075.html), 2024)
- 뒷받침: SK하이닉스는 2024년 HBM 재고를 모두 판매했고, 다른 공급원이 GPU 제조사에 도움이 될 수 있다고 보도됐다. ([reuters.com](https://www.reuters.com/technology/micron-starts-mass-production-its-memory-chips-use-nvidias-ai-semiconductors-2024-02-26/), 2024)
- 뒷받침: HBM 생산은 수율과 웨이퍼 투입량 제약 때문에 첨단공정 웨이퍼 투입의 35%를 차지할 것으로 예상됐다. ([trendforce.com](https://www.trendforce.com/presscenter/news/20240520-12143.html), 2024)
- 반박: OECD는 HBM 공급자가 SK하이닉스·삼성·마이크론에 집중돼 있다고 설명하며, 한국 기업만의 독점 구조로 보지 않았다. ([oecd.org](https://www.oecd.org/en/publications/competition-in-artificial-intelligence-infrastructure_623d1874-en/full-report/component-5.html), 2025)
- 반박: 마이크론은 엔비디아의 차세대 H200용 HBM3E 양산을 시작했다. ([reuters.com](https://www.reuters.com/technology/micron-starts-mass-production-its-memory-chips-use-nvidias-ai-semiconductors-2024-02-26/), 2024)
- 반박: 삼성의 HBM3E는 엔비디아 테스트를 통과했어도 당시 공급계약은 아직 체결되지 않았고, 12단 제품은 테스트를 통과하지 못했다. ([reuters.com](https://www.reuters.com/technology/artificial-intelligence/samsungs-8-layer-hbm3e-chips-clear-nvidias-tests-use-sources-say-2024-08-06/), 2024)
- 반박: OECD는 DRAM이 표준을 따르며 속도·용량·전력효율 중심으로 차별화되고 가격 변동성이 크다고 설명했다. ([oecd.org](https://www.oecd.org/en/publications/competition-in-artificial-intelligence-infrastructure_623d1874-en/full-report/component-5.html), 2025)
- 찾지 못한 점: 한국의 HBM 공급 제약이 국가 간 정책 협상에서 실제 양보·합의로 이어졌다는 공식 사례는 찾지 못했다. 제시된 자료는 기업 간 공급·인증·가격 및 증설 제약을 보여 주며, 고객별 장기계약의 구체적 가격 조건도 공개되지 않았다.
- 주의: 인용문에서 확인되지 않은 수치 200

### 2. 한국의 AI 서비스·모델 생태계는 해외 빅테크의 클라우드와 기반모델에 구조적으로 의존한다.

**과장** — 국내 클라우드 이용 조사에서 AWS 이용 비중이 60.2%이고 MS·구글도 각각 24.0%·19.9%여서, AI 서비스를 위한 클라우드 층에서 해외 빅테크 의존은 매우 크다. 정부도 글로벌 AI 반도체 시장의 특정 기업 의존이 매우 크다고 진단한다. 다만 네이버는 자체 데이터센터·클라우드·프롬스크래치 LLM을 운영하고 있어, 한국의 AI 서비스·모델 생태계 전체가 해외 클라우드·기반모델 API에 구조적으로 의존한다고 일반화하기는 넓다.

- 뒷받침: 과기정통부 조사 기준 국내 클라우드 서비스 이용 비중에서 AWS는 60.2%, MS는 24.0%였다. ([yna.co.kr](https://www.yna.co.kr/view/GYH20240722000500044), 2024)
- 뒷받침: 정부는 글로벌 AI 반도체 시장이 특정 기업에 매우 크게 의존한다고 밝혔다. ([gov.kr](https://www.gov.kr/portal/ntnadmNews/4681668), 2026)
- 뒷받침: 국내 민간 클라우드 시장에서 AWS·MS·구글의 이용 비중은 각각 60.2%, 24.0%, 19.9%로 제시됐다. ([wowtv.co.kr](https://www.wowtv.co.kr/NewsCenter/News/Read?articleId=A202412090202), 2024)
- 반박: 네이버는 자체 개발 LLM·슈퍼컴퓨터·데이터센터·클라우드를 포함한 AI 가치사슬을 구축했다고 밝혔다. ([navercorp.com](https://www.navercorp.com/story/storyDetail?seq=32471), 2025)
- 반박: 네이버는 세종 데이터센터에서 60만 유닛의 서버를 운영할 수 있다고 밝혔다. ([navercorp.com](https://navercorp.com/story/storyDetail?seq=2359), 2023)
- 반박: 네이버는 HyperCLOVA X를 프롬스크래치로 자체 개발한 초거대 언어모델이라고 소개한다. ([navercorp.com](https://www.navercorp.com/tech/hyperclovax), 연도 모름)
- 찾지 못한 점: 국내 AI 서비스·모델 개발사가 해외 기반모델 API를 얼마나 쓰는지, 국내외 GPU·AI 가속기 조달 비중이 각각 얼마인지를 집계한 공공 통계 또는 원자료는 찾지 못했다. 네이버의 자체 모델·데이터센터 사례도 엔비디아와의 고성능 슈퍼컴퓨터 플랫폼 협력을 명시하므로, 이 사례만으로 가속기 자립까지 입증되지는 않는다.

### 3. 엔비디아는 AI용 GPU 시장에서 80%를 넘는 점유율을 보유한다.

**사실** — 데이터센터에서 AI 애플리케이션에 쓰이는 GPU를 매출 기준으로 집계한 Futurum Intelligence의 2024년 초 추정치는 엔비디아 92%로, ‘80%를 넘는다’는 주장에 직접 부합한다. 다만 이 비율은 모든 GPU가 아니라 데이터센터 AI용 GPU이며, AI 칩 전체·AI 가속기·일반 PC GPU와는 분모가 달라 하나의 보편적 점유율로 읽어서는 안 된다.

- 뒷받침: Futurum Intelligence는 데이터센터 AI 애플리케이션용 GPU 시장에서 2024년 초 엔비디아 점유율을 92%로 추정했다. ([futurumgroup.com](https://futurumgroup.com/press-release/futurum-intelligence-releases-ai-chipset-market-share-analysis-5-year-forecast-revealing-vendor-revenue-and-growth/), 2024)
- 뒷받침: ETRI 학술지는 엔비디아가 2022년 AI 반도체 시장의 92%를 점유했다고 서술했다. ([ettrends.etri.re.kr](https://ettrends.etri.re.kr/ettrends/211/0905211011/079-088.%20%EC%8B%A0%EA%B0%95%EC%84%A0_211%ED%98%B8%20%EC%B5%9C%EC%A2%85.pdf), 2024)
- 반박: Mizuho Securities의 추정 범위는 AI 모델 학습·배포용 AI 칩 시장에서 엔비디아 점유율을 70%~95%로 제시해, 시장 정의에 따라 80% 미만도 가능한 것으로 나타낸다. ([cnbc.com](https://www.cnbc.com/2024/06/02/nvidia-dominates-the-ai-chip-market-but-theres-rising-competition-.html), 2024)
- 반박: Jon Peddie Research의 일반 GPU 통계는 AI용 GPU가 아닌 전 세계 PC 기반 GPU를 대상으로 하며, 통합·외장 GPU와 데스크톱·노트북·워크스테이션을 포함한다. ([jonpeddie.com](https://www.jonpeddie.com/news/q424-pc-gpu-shipments-increased-by-4-4-from-last-quarter/), 2025)
- 찾지 못한 점: Futurum 자료는 데이터센터 AI 애플리케이션용 GPU의 ‘점유율’을 제시하고, 연구가 18개 공급사와 제품군별 매출을 분석했다고 설명하지만, 공개 본문에는 공급사별 매출 원자료·산식은 없다. ETRI의 2022년 92%는 ‘AI 반도체’ 전체라는 더 넓은 범주이고 인용 원자료의 산식도 본문에 없다. 따라서 ‘AI용 GPU’의 전 세계 출하량 기준 또는 모든 AI 가속기를 포함한 기준에서 항상 80% 초과라고 일반화할 수는 없다.
- 주의: 인용문에서 확인되지 않은 수치 2022

### 4. 네이버는 차세대 HyperCLOVA X의 학습·운영을 위해 엔비디아와 고성능 슈퍼컴퓨터 플랫폼을 구축한다.

**사실** — 네이버는 2025년 3월 공식 발표에서 차세대 HyperCLOVA X를 그해 5월 공개할 예정이라고 하면서, 이 모델의 효율적인 데이터 학습과 안정적 운영을 위해 엔비디아와 협력한 고성능 슈퍼컴퓨터 플랫폼을 이미 “구축했습니다”라고 밝혔다. 따라서 플랫폼은 발표 당시 계획만이 아니라 네이버가 구축 완료로 밝힌 대상이며, 다만 공개 자료만으로는 엔비디아가 GPU 공급·시스템 통합·공동 설계 중 어느 역할을 맡았는지와 실제 가동 성과는 확인되지 않는다.

- 뒷받침: 네이버는 차세대 HyperCLOVA X의 효율적 데이터 학습과 안정적 운영을 위해 엔비디아와 협력해 고성능 슈퍼컴퓨터 플랫폼을 구축했다고 밝혔다. ([navercorp.com](https://www.navercorp.com/story/storyDetail?seq=32471), 2025)
- 뒷받침: 독립 보도는 네이버클라우드와 엔비디아가 동아시아용 소버린 AI 시스템과 관련 사업 모델을 구축하기 위해 긴밀히 협력한다고 보도했다. ([koreajoongangdaily.com](https://www.koreajoongangdaily.com/business/naver-announces-groundbreaking-nvidia-partnership-on-sovereign-ai-for-east-asia/12122631), 2025)
- 반박: 독립 보도는 당시 양사가 현지 파트너십을 형성하는 단계라고도 전해, 고성능 슈퍼컴퓨터 플랫폼의 실제 가동이나 세부 구축 완료를 독립적으로 확인해 주지는 않는다. ([koreajoongangdaily.com](https://www.koreajoongangdaily.com/business/naver-announces-groundbreaking-nvidia-partnership-on-sovereign-ai-for-east-asia/12122631), 2025)
- 반박: 네이버의 2022년 발표은 NVIDIA DGX SuperPOD의 운영 사실을 말하지만, 이는 2025년 차세대 HyperCLOVA X용 플랫폼 자체의 가동 증거는 아니다. ([navercorp.com](https://www.navercorp.com/en/media/pressReleasesDetail?seq=30730), 2022)
- 찾지 못한 점: 엔비디아의 구체적 기여(예: GPU 공급, DGX 시스템 제공, 네트워킹·소프트웨어 통합, 공동 운영)와 해당 2025년 플랫폼의 사양·위치·가동 개시일을 밝힌 원자료는 찾지 못했다. 독립 자료도 플랫폼 자체가 실제 가동 중임을 확인하지 않는다.
- 주의: 인용문에서 확인되지 않은 수치 3

