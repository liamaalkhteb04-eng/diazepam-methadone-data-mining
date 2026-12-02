[최종 PDF](report/Diazepam_Methadone_Data_Mining_Report.pdf) · [실제 사용한 Solar 작성 프롬프트](skill/r10/Solar_prompt.txt) · [검증 요약](experiment/validation/README.md)

# Diazepam–Methadone Data Mining — 공개용 사본

2026-12-02에 보완한 r13의 **최종 8쪽 보고서**와 공개 가능한 재현 자료입니다. [DOCX](report/Diazepam_Methadone_Data_Mining_Report.docx)와 PDF는 기존 최종 파일을 수정 없이 복사했습니다. **6쪽**에 CYP2C19 개인차 Figure4와 정신질환 세 사례 비교가 있습니다. 새 보고서 작성·Solar 호출은 하지 않았습니다. [비로그인 링크 확인](experiment/validation/anonymous_github_access.json)과 [새 clone의 오프라인 재현 검사](experiment/validation/anonymous_clone_reproduction.json)를 실제로 통과했습니다.

## 공개 범위

수업 전체373행 목록·원본 엑셀·교수님 공지 발췌·논문 초록/전문·논문 표 이미지·참여자별 임상/유전형 원자료는 포함하지 않습니다. 그 내용이 중복된 과거 Solar 요청 원문·입력 묶음·개인용 로그·압축본도 공개본에 넣지 않았습니다. 원래 로컬 원본은 별도 보존했습니다.

대신 **적격 A59개/B62개 약물의 ChEMBL 표적 ID 집합**, 그룹 통계 CSV, 직접 작성한 짧은 근거 요약과 출처 ID·링크를 포함했습니다. [공개 범위 기록](data/public_release_scope.json)과 [근거 요약](data/public_evidence_summaries.json)을 참고하세요. 인용은 원문 복사나 재배포 허락을 대신하지 않으며, 이 저장소는 별도 제3자 자료에 포괄적 라이선스를 부여하지 않습니다.

## 재계산되는 값과 보존한 집계값

- 공개 입력에서 다시 계산: 공통23개 약물의253개 고유 쌍, 정확한 Jaccard 분수, 양쪽0점173쌍·같은 양수13쌍·변화67쌍, 증가29·감소38, 중심 조합 A/B 공유 표적0개.
- Table1의 **수업373행·고유CID320개·연결CID243개 및 당시 DB 추출 건수는 저장된 검증 집계값**입니다. 원본을 제외했으므로 원래 목록 전체에서 이 수를 새로 계산하지 않습니다. A59/B62·공통23·253쌍은 공개 표적 집합으로 검산합니다. [집계 범위](data/aggregate_provenance.json)
- Figure1은 공개 ID 연결과 파생 gene–term 요약, Figure2는 공개 표적 집합의 재계산, Figure3은 기존 여섯 셀의 그룹 통계 전사, Figure4는 확인된 PM/EM 중앙값·IQR로 재생성합니다.

| 경로 | 내용 |
|---|---|
| [data/inputs/](data/inputs/) | 전체 수업 목록을 포함하지 않는 적격 표적 집합·표적 사전·그룹 통계 |
| [data/public_evidence_summaries.json](data/public_evidence_summaries.json) | 원문 초록을 대신하는 자체 요약·PMID·링크·해석 범위 |
| [data/reported/](data/reported/) | Table1 보존 집계와 Table2 검증 수치 |
| [experiment/reproduce.py](experiment/reproduce.py) | 공개 입력으로253쌍과 네 그림을 재계산 |
| [experiment/r10_outputs/](experiment/r10_outputs/) | 재생성 CSV·네 그림·두 표. r10은 재사용 경로명이며 보고서는 최신 r13 |
| [skill/r10/Solar_prompt.txt](skill/r10/Solar_prompt.txt) | 실제12월2일 system 프롬프트, 원래 파일 내용 그대로 |
| [skill/r10/작성규칙.md](skill/r10/작성규칙.md) | 실제 user 근거 묶음에 포함된 작성 규칙 |
| [report/generation/latest/](report/generation/latest/) | 실제 모델의 저장된 응답·보고서JSON·상태. 원래 요청 본문은 제외 |
| [report/generation/provenance.json](report/generation/provenance.json) | 과거 요청의 SHA256·모델·설정·실제 스킬 경로·생성 횟수 |

## 오프라인 재현

```powershell
git clone https://github.com/liamaalkhteb04-eng/diazepam-methadone-data-mining.git
cd diazepam-methadone-data-mining
```

Python3.13과 [requirements.txt](requirements.txt)의 패키지가 필요합니다. 설치 시에만 패키지 저장소 접속이 필요합니다. PDF 조립에는 LibreOffice26.2.7.3 또는 호환 버전의 `soffice`/`soffice.com`을 PATH에 등록하세요. 설치 경로는 코드에 고정하지 않았습니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

아래 명령의 `python`은 필요한 패키지가 설치된 Python입니다. 가상환경을 사용한다면 `.\.venv\Scripts\python.exe`로 바꿀 수 있습니다. 현재 경로는 이 README가 있는 저장소 루트입니다.

### 1. 공개 입력에서 분석·그림 재현 — API 호출 없음

```powershell
python -B experiment/reproduce.py
```

정확한 점수·분류·증감과 Figure1–4를 다시 만듭니다. [reproduction.json](experiment/validation/reproduction.json)에 검사 결과를 저장합니다. 핵심 CSV·네 그림을 포함한10개 산출물의 해시는 기존 최종본과 비교합니다. 수업 원본·원문 초록·참여자별 자료를 열지 않습니다.

### 2. 저장된 Solar 응답으로 문서 조립 — 새 작성·Solar 호출 없음

```powershell
python -B experiment/assemble_report.py --version v1 --output report/rebuilt
```

최종 PDF·DOCX를 덮어쓰지 않고 새 폴더에 조립합니다. 출력 폴더가 이미 있으면 새로운 `--output`을 지정하세요. LibreOffice가 PATH에 없다면 해당 환경의 `--office-exe`를 명령 실행 시 전달할 수 있습니다. 원시 응답과 보고서 JSON, 수치와 핵심 결론을 검증하며 문장을 직접 고치지 않습니다.

### 3. 공개용 입력 사본 확인 — 전송하지 않음

```powershell
python -B experiment/assemble_public_input.py
```

[public_input.json](data/public_input.json)을 조립할 뿐 **Solar API에 보내지 않습니다**. 이 입력은 자체 요약과 집계값을 사용한 **공개용 사본**이며, 과거 실제 요청과 바이트가 같은 입력이 아닙니다. 원래 요청의 해시와 실제 스킬은 보존했지만 원문이 포함된 전체 요청을 공개 자료만으로 복원했다고 주장하지 않습니다. 새 Solar 호출 기능은 공개 재현 절차에 포함하지 않았습니다.

## 생성 기록 구분

1. **2026-11-30 기존 r13:** 동일 최종 입력으로 독립 생성2회. [과거 상태 기록](report/generation/history/20261130/)을 보관했습니다.
2. **2026-12-02 최신 r13 수정본:** 실제 `solar-pro4-260806` 요청1회·자동 재시도0회. 새 입력에 대한 독립2회 생성 검증은 하지 않았습니다.
3. **이번 공개용 정리·재현·업로드:** Solar 호출0회. 기존8쪽 보고서의 본문·캡션은 변경하지 않았습니다.

## 해석 한계

PMID16702892 표3의 여섯 값은 기존 전사이며 신규 원표 대조가 아닙니다. CYP2C19 PM18(13–21)분·EM10(8–12)분은 다른 마취제도 사용한 수술 환자 연구의 중앙값·IQR입니다. 병용 환자의 유전형별 위험률을 추정하지 않습니다. OPRM1–OUD는 사람 유전학, GABRA1/GABRG2–불면증은 같은 원연구의 두 주석, GABRG2–불안은 리뷰 텍스트마이닝으로 구분합니다. 표적 비중첩·공유CYP·통계적 유의성만으로 상승작용이나 운전 위험을 확정하지 않습니다.

[출처 및 제3자 자료 안내](SOURCE_NOTICES.md) · [공개 전 점검](experiment/validation/public_release_audit.json)
