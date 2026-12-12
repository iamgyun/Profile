# LISAthon-ADAPT 2026 Writeups

총 27개 문제의 개별 라이트업을 o1–o6 순서로 모았다.

## 목차

- o1
  - [Chimera](#writeup-01)
  - [Random Bytes](#writeup-02)
  - [Unpublished Positions](#writeup-03)
  - [Four Eyes](#writeup-04)
- o2
  - [Verifier Mirage](#writeup-05)
  - [Borrowed Voice](#writeup-06)
  - [Long Division](#writeup-07)
  - [Sisyphus](#writeup-08)
  - [Odd Frame](#writeup-09)
- o3
  - [Ghost Account](#writeup-10)
  - [Ephemeris](#writeup-11)
  - [Tacet](#writeup-12)
  - [Shuttle Control — Dispatch Protocol](#writeup-13)
  - [Downlink Deputy](#writeup-14)
- o4
  - [Vendored](#writeup-15)
  - [Textbook Settlement](#writeup-16)
  - [Secure Settlement](#writeup-17)
  - [Sixty Cycles](#writeup-18)
  - [Trade Gateway](#writeup-19)
  - [CANDrive](#writeup-20)
  - [Fixpoint](#writeup-21)
- o5
  - [Silent Patch](#writeup-22)
  - [The Impostor's Answer](#writeup-23)
  - [Cube Root of Trust](#writeup-24)
  - [Plug & Charge](#writeup-25)
- o6
  - [Break Glass](#writeup-26)
  - [Honest Oracle](#writeup-27)

## 점검 메모

- 원본 Markdown 27개 모두 필수 4개 절과 Flag 절의 `LISATHON{...}` 값을 포함한다. 제공된 해결 목록의 27개 문제 및 Category와 일치한다.
- `Sixty Cycles`의 `reconstructed_capture.zc`는 작업 디렉터리의 `.vault_dynamic/`에 보관돼 있다. 원본 `se22-vault open`으로 복호화 결과를 재검증했다.
- `Unpublished Positions`의 `python3 -B solve.py ...`는 `rtgs` 디렉터리에서 실행해야 한다.
- 일부 문서의 항목 표기 방식은 콜론·대시·굵은 글씨로 서로 다르다. 모든 플래그의 서버 제출 결과를 이번 점검에서 독립적으로 재실행한 것은 아니다.

---

## o1

<a id="writeup-01"></a>

### Chimera

#### 1. Challenge
- Category: Pwn
- Difficulty: ★★★★ (제공 `README.txt` 기준)
- 문제 요약: 16개 slot을 가진 VM에서 정상 `REF`로 접근할 수 없는 cell array 영역의 mission key를 읽는다. Flag는 원격 서비스에만 있다.

#### 2. Analysis
- 핵심 원리: 각 slot은 16바이트이며, 32-bit tag와 64-bit value가 분리되어 있다. `ref`는 생성 시 user cell 범위를 검사하고, `read`는 slot의 `REF` tag를 확인한다.
- 주요 발견: `swap`은 두 slot의 **value만** 교환하고 tag는 유지한다. 따라서 합법적인 `REF` slot에 범위 밖 index를 `INT` value로 옮길 수 있다. Flag 데이터는 `cells[1024..1039]`에 64-bit 단위로 저장된다.

#### 3. Solution
- 핵심 풀이 아이디어: `REF` tag를 유지한 채 value만 임의의 cell index로 바꾸는 type confusion을 이용한다.
- 실제 수행: `ref 1 0`으로 slot 1을 `REF`로 만든다. 각 index `1024..1039`에 대해 `int 0 <index>`, `swap 0 1`, `read 1`을 실행한다. 출력된 signed decimal을 unsigned 64-bit little-endian으로 변환해 이어 붙인다. 재현 코드는 `chimera/solve.py`이며 실행 명령은 `python3 solve.py ctf.schlisa.org 32533`이다.
- 결과 검증: 원격 cell 값에서 복원한 문자열이 `LISATHON{...}` 형식과 일치했다.

#### 4. Flag
`LISATHON{a_number_wore_a_pointers_mask}`


<a id="writeup-02"></a>

### Random Bytes

#### 1. Challenge
- Category: Pwn
- Difficulty: 공식 표기 없음
- 문제 요약: MTProto 2.0을 사용하는 원격 gateway에서 예측 불가능해야 할 encrypted reply padding을 이용해 서버의 Flag를 읽는다. 제공된 `flag.txt`는 placeholder다.

#### 2. Analysis
- 핵심 원리: `append_padding`은 stack에 0x418바이트를 확보한 뒤 초기화하지 않은 영역을 encrypted plaintext의 padding으로 복사한다. 정상적으로 복호화·검증한 `pong` 응답에서도 stack 잔여 데이터가 노출된다.
- 주요 발견: 반복한 `ping`의 padding에서 stack canary와 PIE·libc pointer를 얻을 수 있다. 별도로 `handle_service`는 최대 약 64 KiB의 message body를 0x1008바이트 local buffer에 복사한다. Binary에는 PIE, full RELRO, NX, stack canary가 적용되어 있어 누출값을 이용한 ROP가 필요하다.

#### 3. Solution
- 핵심 풀이 아이디어: padding 정보 누출로 보호 기법에 필요한 값을 복원한 뒤, 큰 encrypted message로 stack overflow를 일으킨다.
- 실제 수행: `tgdc_client.py`로 MTProto handshake를 완료하고 유효한 `ping`을 반복해 canary 및 PIE·libc base를 계산했다. `random_bytes/solve.py`는 overflow payload에 canary를 복구하고 supplied libc의 gadget으로 `system("cat /opt/tg/flag.txt")`를 호출한다. 실행 명령은 `python3 -B solve.py ctf.schlisa.org 32534`이다.
- 결과 검증: gateway의 정상 encrypted `pong`을 수신한 뒤 같은 연결의 raw output에서 Flag를 확인했다.

#### 4. Flag
`LISATHON{p4dd1ng_th4t_w4s_n3v3r_r4nd0m}`


<a id="writeup-03"></a>

### Unpublished Positions

#### 1. Challenge
- Category: Forensic
- Difficulty: 공식 표기 없음
- 문제 요약: 9일의 authentic closing balances를 기준으로 RTGS production engine의 실제 계산 방식을 알아내고, 10일의 24개 closing balances를 bank-table 순서로 복원해 `flag.sealed`를 연다.

#### 2. Analysis
- 핵심 원리: journal의 `PAY`, `AMEND`, `CANCEL`, `CUTOFF`를 파일 순서대로 처리한다. 송금액은 환율을 적용해 KRW로 환산하고 `round_half_even`으로 반올림하며, 우선순위별 queue와 FIFO release worklist가 결제를 결정한다.
- 주요 발견: vendor `SPEC.md`대로 9일 journal을 replay하면 authentic CSV의 24개 잔액과 일치하지 않는다. Production engine은 `PAY` 때의 currency minor-unit exponent를 cache한다. `AMEND`에서는 새 currency의 `rate_e4`를 쓰지만 exponent는 원래 `PAY`의 값을 계속 사용한다. JPY→KWD 변경에서 이 차이가 1,000배가 된다.

#### 3. Solution
- 핵심 풀이 아이디어: `AMEND` 평가식을 `round_half_even(new_amount_minor × new_rate_e4 / (10^original_exponent × 10^4))`로 수정해 production behavior를 재현한다.
- 실제 수행: `rtgs/solve.py`로 9일 journal을 replay해 published CSV의 24개 잔액과 전부 일치하는지 확인했다. 그 잔액이 10일 opening balances와 같은지도 확인한 뒤 10일 journal을 처리했다. 복원한 답은 다음과 같다.

```text
KOEXKRSE=241537064874;HVBKKRSE=55522108659;SHBKKRSE=6166024314;NACFKRSE=40358676524;CZNBKRSE=83597684870;IBKOKRSE=3763909770;KODBKRSE=7402240585;DAEBKR22=80934735941;PUSBKR2P=124922373;KWABKR22=80156850765;JEONKR22=223638414019;CJUBKR22=167721274079;KYNAKR22=352522840003;SCBLKRSE=688787362;CITIKRSX=119684351518;HSBCKRSE=650215595;BOFAKR2X=3394763246;CHASKRSX=145175990998;DEUTKRSE=2598053152;BNPAKRSE=50385597665;MHCBKRSE=11131803786;BOTKKRSX=3028827952;ICBKKRSE=332197560324;NFFCKRSE=226617301626
```

- 결과 검증: 위 문자열을 제공된 `unseal.py`에 전달해 실제 Flag가 출력됐다. `python3 -B solve.py /mnt/c/Users/hyeon/Downloads`로 재현할 수 있다.

#### 4. Flag
`LISATHON{th3_3xp0n3nt_n3v3r_f0ll0w3d_th3_curr3ncy}`


<a id="writeup-04"></a>

### Four Eyes

#### 1. Challenge
- Category: Misc
- Difficulty: 공식 표기 없음
- 문제 요약: treasury desk의 대기 송금 네 건에 대해 각각 다른 두 사람의 유효한 approval code를 받아 모두 출금한다. 승인자 중 적어도 한 명은 Treasury 소속이어야 한다.

#### 2. Analysis
- 핵심 원리: 요청액은 현재 시각까지 발표된 최신 FX rate로 환산해 원 단위에서 내림한다. 승인 한도는 해당 wire뿐 아니라 같은 beneficiary에게 당일 이미 지급된 금액까지 합산해 검사하며, gateway가 출금 시점에도 다시 확인한다.
- 주요 발견: 해당 라운드의 적용 환율은 SGD 1,054.38, USD 1,380.89, JPY 9.69 KRW였다. Arum Textiles 두 건의 누적액은 650,355,830원, Sol Energy의 기존 지급액을 포함한 누적액은 480,806,210원이었다. Hana Shin은 W-9305의 initiator이므로 그 건에는 서명할 수 없다.

#### 3. Solution
- 핵심 풀이 아이디어: 각 wire의 정확한 KRW equivalent와 beneficiary 누적액을 계산하고, 재검사 시점까지 한도가 충분한 재직 승인자 두 명을 고른다.
- 실제 수행: 한 번에 한 건씩 approval을 요청하고 다음 순서로 출금했다.

| 출금 순서 | Wire | 요청 KRW | 승인자 |
| --- | --- | ---: | --- |
| 1 | W-8451 | 250,414,735 | Jiwoo Lee · Hana Shin |
| 2 | W-1108 | 399,941,095 | Jiwoo Lee · Hana Shin |
| 3 | W-7711 | 150,003,535 | Jiwoo Lee · Hana Shin |
| 4 | W-9305 | 90,698,236 | Jiwoo Lee · Siwoo Park |

- 결과 검증: 총 8개의 유효한 approval code를 사용해 네 건을 모두 출금했다. 페이지에 `All four wires are released.`와 Flag가 표시됐고 gateway rejection은 없었다. Code는 라운드마다 새로 발급된다.

#### 4. Flag
`LISATHON{f0ur_3y3s_n0_spl1t_w1r3s_639d16abe6d8}`


---

## o2

<a id="writeup-05"></a>

### Verifier Mirage

#### 1. Challenge
- Category — Pwn
- Difficulty — 제공 자료에 별도 표기 없음
- 문제 요약 — 512바이트 scratch만 접근할 수 있도록 static verifier가 검사하는 register bytecode VM에서, 더 큰 arena의 `0x1000` 위치에 놓인 flag를 읽는다.

#### 2. Analysis
- `MOV64_REG`는 register의 abstract state 전체를 복사한다. `MOV32_REG`는 목적지의 32-bit value만 갱신하고 기존 pointer provenance range를 남긴다.
- scratch pointer를 복사한 `r2`에 `MOV32_REG`로 `0x1000`을 넣으면 runtime 값은 `0x1000`이지만 verifier의 range는 0으로 남는다. 이를 다른 scratch pointer `r4`에 더하면 verifier는 scratch 범위로 판단하고 runtime은 arena의 flag 위치를 가리킨다.

#### 3. Solution
- 초기 scratch의 첫 8바이트에 little-endian `0x1000`을 넣었다. `LDX`로 값을 읽어 `MOV32_REG r2, r3`을 수행한 뒤 `ADD64_REG r4, r2`로 범위가 잘못 추적되는 pointer를 만들었다.
- `LDX`와 `STX` 16쌍으로 flag slot의 `0x80`바이트를 scratch에 복사했다. 최종 program은 38개 instruction으로 구성된다.
- `vm-verifier/solve.py`를 팀 shell의 `127.0.0.1:9187`에 실행해 scratch dump에서 flag를 확인했다.

#### 4. Flag
`LISATHON{v3r1f13r_s4w_4_m1r4g3_32b1t_z3xt}`


<a id="writeup-06"></a>

### Borrowed Voice

#### 1. Challenge
- Category: Forensic
- Difficulty: 공식 난이도 미기재
- 문제 요약: `0x7A1` heartbeat만 보내야 하는 telematics unit이 다른 CAN ID로 송신한 frame을 `drive.tlg`에서 찾는다. 위조 frame을 capture 순서의 `ID#DATA` 형식으로 나열하고 SHA-256을 구해 sealed flag를 연다.

#### 2. Analysis
- `LOGGER_FORMAT.md`에 따라 `TLG1` record의 16-bit tick wrap을 복원했다. 각 ID의 byte 6 하위 nibble은 counter, byte 7은 check byte다. 위조 frame도 두 값이 유효하므로 payload 검사만으로 송신자를 구분할 수 없다.
- `0x1D0`, `0x2B4`, `0x33C`의 일부 연속 구간은 원래 제어기와 다른 송신 시계 오차를 보이며, 그 오차가 `0x7A1` heartbeat와 일치한다. 구간이 끝나면 각 ID의 원래 주기로 돌아온다. 구간 경계는 gateway가 검사하는 counter cycle에 맞춰져 있다.
- 확인된 위조 구간은 18개이고, 해당 frame은 총 2,952개다.

#### 3. Solution
- `can-forensic/segment_starts.py`에서 별도 oscillator에 맞는 구간 시작점을 분석하고, `can-forensic/solve.py`의 ID별 `[start, end)` 구간으로 위조 frame을 선택했다.
- 선택한 frame을 전체 capture 순서로 정렬해 `ID#DATA`의 upper-case hex로 출력했다. 줄 사이에는 newline 하나만 두고 끝에는 newline을 넣지 않았다. 결과는 `can-forensic/forged_frames.txt`에 저장했다.
- 이 텍스트의 SHA-256은 `8ca77818cde7f23c710f204b90bf9a2f8f4a63ed2c517d6240a2c2aef4d62805`다. `solve.py`가 이 해시로 `flag (1).sealed`의 HMAC을 검증하고 flag를 복호화했다.

#### 4. Flag
`LISATHON{n0_tw0_cryst4ls_t1ck_th3_s4m3}`


<a id="writeup-07"></a>

### Long Division

#### 1. Challenge
- Category — Reverse
- Difficulty — ★★★★☆
- 문제 요약 — stripped ELF `machine`의 affine recurrence를 실제 반복 횟수만큼 진행한 state를 입력해 flag를 해제한다. 문서의 `2^40`은 반올림된 횟수다.

#### 2. Analysis
- 바이너리에서 `P = 2305843009213693951`, `A = 1500450271000000069`, `C = 987654321012345679`, 초기 state `s0 = 1122334455667788991`을 복원했다.
- `0x11e1`의 상수로 실제 횟수 `N = 0x10000000539 = 2^40 + 1337`을 확인했다. recurrence는 `s[k+1] = (A·s[k] + C) mod P`다.
- `2^40`으로 계산한 state `834573949730798146`을 입력하면 `[+] unlocked`가 표시되지만 미끼 flag가 출력된다. 실제 횟수를 사용해야 한다.

#### 3. Solution
- `A^N mod P`를 modular exponentiation으로 구한 뒤 `s[N] = (A^N·s0 + C·(A^N−1)·(A−1)^{-1}) mod P`를 계산했다. 결과는 `1133067032880033584`다.
- `./machine selftest`의 state 값이 recurrence와 맞는 것을 확인했다. 이어 `./machine 1133067032880033584`를 실행해 `[+] unlocked`와 실제 flag 출력을 확인했다.

#### 4. Flag
`LISATHON{clos3d_f0rm_the_recurr3nce_n_was_1337_past_the_round_e4d2}`


<a id="writeup-08"></a>

### Sisyphus

#### 1. Challenge
- Category — Crypto
- Difficulty — ★★★★★
- 문제 요약 — `timelock.json`의 `N`, `g`, `T`에서 `y = g^(2^T) mod N`을 구하고, `SHA256(y의 128-byte big-endian 표현)`을 키로 사용해 vault의 flag를 복호화한다.

#### 2. Analysis
- `g = 2`, `T = 2^45`이며 `N`은 1024-bit 합성수다. 직접 `T`번 제곱하는 대신 `N`을 인수분해하면 `λ(N)`으로 지수를 줄일 수 있다.
- `N`의 한 소인수 `p`는 `p−1`의 최대 소인수가 `1,021,387`인 smooth prime이다. Pollard p−1에서 bound `B = 2^20`을 사용해 `p`를 찾았다.

#### 3. Solution
- `q = N/p`, `λ = lcm(p−1, q−1)`을 구했다. `e = pow(2, T, λ)`와 `y = pow(g, e, N)`으로 계산한 키는 `39153f3aaf323d37aba4834dea9c66ba1c0f54c3ae580db8e5f33ac087a52662`다.
- `SHA256(key || i.to_bytes(4, 'little'))`를 `i = 0, 1, 2`에 대해 이어 붙인 keystream을 `vault.ct`와 XOR해 75-byte flag를 복호화했다.
- `SHA256(key || flag)[:8]`이 `vault.verify`의 `93d3c602383dd90f`와 일치하는 것을 확인했다.

#### 4. Flag
`LISATHON{no_shortcut_down_the_hill_unless_you_factor_the_smooth_prime_8f3d}`


<a id="writeup-09"></a>

### Odd Frame

#### 1. Challenge
- Category — Crypto
- Difficulty — 제공 자료에 별도 표기 없음
- 문제 요약 — padding 없는 RSA-2048 escrow record의 평문 하위 52비트에 든 valet code를 복구한다. `/api/verify`는 제출한 record를 복호화해 평문의 최하위 비트가 0인지 알려 준다.

#### 2. Analysis
- RSA의 곱셈 성질에 따라 `C · (2^{-i})^e mod N`을 제출하면 복호화 결과는 `m · 2^{-i} mod N`이다. `frame` 응답으로 이 값의 parity `b_i`를 얻는다.
- `N`이 홀수이므로 연속한 modular halving의 parity에서 `m ≡ -N · Σ(b_i · 2^i) (mod 2^52)`가 성립한다. 52개 응답으로 필요한 하위 52비트를 계산할 수 있다.

#### 3. Solution
- `fleetkms_solve.py`가 세션 상태를 저장하며 52회 `/api/verify` 결과를 순서대로 수집했다. 저장된 bit로 계산한 valet code는 `2079324563593511`이었다.
- 해당 code를 `/api/unlock`에 제출했다. `fleetkms_state.json`에 기록된 53라운드 응답은 HTTP 200과 `open: true`이며 `trip_log`에 flag가 포함되어 있다.

#### 4. Flag
`LISATHON{l0w_b1ts_f1rst_p4r1ty_p33l}`


---

## o3

<a id="writeup-10"></a>

### Ghost Account

#### 1. Challenge
- Category: Pwn
- Difficulty: 제공 자료에 미기재
- 문제 요약: Hanbit Bank의 account merge 후 남은 객체를 이용해 `admin-root` 계정을 위조하고 vault flag를 읽는다.

#### 2. Analysis
- `merge(0, 1)`은 source account를 해제하지만 slot 0의 포인터를 지우지 않아 use-after-free가 발생한다.
- account와 review 관련 객체는 같은 `malloc(0x50)` 크기를 사용한다. Review 생성·삭제 순서를 조절하면 review evidence가 해제된 account 0의 chunk를 재사용한다.
- account 구조에서 owner는 evidence 시작 부분에, balance와 role은 evidence 기준 각각 `0x20`, `0x28`에 놓인다. Vault는 owner=`admin-root`, 충분한 balance, admin role을 검사한다.

#### 3. Solution
- account 0과 1을 만들고 `merge(0, 1)`로 slot 0에 dangling pointer를 남겼다.
- 첫 review를 생성·삭제해 tcache 순서를 조절했다. 두 번째 review의 64-byte evidence로 owner=`admin-root`, balance=`1,000,000`, role=`2`를 기록했다.
- Vault 메뉴에 account slot 0을 제출했다. 기존 `ghost_account/solve.py`를 원격 서비스에 실행해 flag 출력을 확인했다.

#### 4. Flag
`LISATHON{a_closed_account_still_answers_the_phone}`


<a id="writeup-11"></a>

### Ephemeris

#### 1. Challenge
- Category: Pwn
- Difficulty: ★★★★
- 문제 요약: 고정 크기 slab store에서 유효한 ADMIN record를 위조해 `activate`로 mission key를 받는다.

#### 2. Analysis
- 각 slot은 64 bytes로, 8-byte header(`<BBHI>`)와 56-byte data 영역으로 구성된다.
- `resize`는 실제 data 용량 56을 넘는 size 64를 허용한다. 이후 `set`은 선언된 size만 검사해 인접 slot의 header까지 쓸 수 있다.
- Integrity tag는 record ID, role, size에서 계산된다. 32-bit 연산으로 `rol32(((((id << 8) + role) ^ 0x5BD1E995) * 0x9E3779B1) ^ (size * 0x9E3779B1), 13) ^ 0xC0FFEE11`이다.

#### 3. Solution
- `alloc 0`, `resize 0 64` 후 data 56 bytes와 slot 1의 header 8 bytes를 한 번에 `set 0`으로 기록했다.
- Slot 1 header를 `used=1`, `role=7`(ADMIN), `size=0`, tag=`0x5921b6dc`로 위조했다. Header bytes는 `01 07 00 00 dc b6 21 59`이다.
- `activate 1`을 호출했다. 기존 `ephemeris/solve.py`의 원격 실행에서 `UPLINK AUTHORISED`와 flag를 확인했다.

#### 4. Flag
`LISATHON{0ne_m1ss1ng_cl4mp_f0rg3d_th3_upl1nk}`


<a id="writeup-12"></a>

### Tacet

#### 1. Challenge
- Category: Pwn
- Difficulty: 제공 자료에 미기재
- 문제 요약: 메모리 속 key를 읽을 수 있지만 출력 명령이 없는 one-instruction machine에서 `HALT` 또는 `TIMEOUT` 한 비트만으로 key를 복원한다.

#### 2. Analysis
- 명령 `(A, B, C)`는 `mem[B] -= mem[A]`를 수행하고 결과가 0 이하이면 `C`로 분기한다. 범위 밖 메모리 접근은 `HALT`, 무한 반복은 100,000 step 이후 `TIMEOUT`이 된다.
- `tacet_solve.py`의 이미지 `[1024+i, 9, 6, 4096, 0, 0, 9, 9, 6, threshold]`는 첫 명령에서 `mem[9] = threshold - key[i]`를 만든다.
- 결과가 0 이하이면 주소 6의 자기 뺄셈 루프에 빠져 `TIMEOUT`이다. 양수이면 주소 3의 범위 밖 인덱스 `4096`으로 `HALT`한다. 즉 `TIMEOUT ⇔ key[i] ≥ threshold`다.

#### 3. Solution
- 알려진 접두사 `LISATHON{` 뒤의 각 위치에 대해 위 이미지를 `IMG 10 ...` 형식으로 전송하도록 코드를 작성했다.
- `threshold`를 바꾸며 ASCII 범위 `32–126`을 이분 탐색하고 `}`를 찾으면 종료하도록 했다.
- 이전 작업 기록에서 로컬 더미 flag를 복원한 뒤, 같은 추출기를 팀 셸의 실제 `127.0.0.1:9189` 서비스에 실행해 아래 flag 전체를 확인했다.

#### 4. Flag
`LISATHON{n0_0utput_0nly_wh3th3r_1t_h4lts_w31rd_m4ch1n3}`


<a id="writeup-13"></a>

### Shuttle Control — Dispatch Protocol

#### 1. Challenge
- Category: Networking
- Difficulty: 제공 자료에 미기재
- 문제 요약: 한 TCP 연결에서 Fibonacci 계산, 1.4–1.6초 dispatch window, session hash 확인을 순서대로 통과한다.

#### 2. Analysis
- Stage 1은 `F(N) mod 1,000,000,000`을 1초 안에 요구한다. Fast doubling으로 `O(log N)`에 계산할 수 있다.
- Stage 2는 서버가 `GO!` prompt를 보내기 시작한 시점부터 약 1.5초 뒤에 `LISA_DISPATCH`가 도착해야 한다. Prompt 수신과 응답 송신의 network delay를 보정해야 한다.
- Stage 3은 `SHA-256(nonce 문자열 + Stage 1 답의 10진 문자열)`을 64자리 lowercase hex로 전송한다. 세 단계 모두 같은 연결을 사용한다.

#### 3. Solution
- `shuttle_dispatch_solve.py`에서 분할·합쳐져 도착하는 데이터를 buffer에 모아 prompt별로 처리했다. Fast doubling으로 답을 계산해 newline으로 전송했다.
- Stage 1 응답 전송부터 Stage 2 prompt 수신까지의 RTT를 측정하고, 수신 시각부터 `1.5초 - RTT`를 기다려 `LISA_DISPATCH`를 보냈다.
- 받은 nonce에 Stage 1 답을 이어 SHA-256을 계산해 전송했다. 원격 실행에서 세 단계 통과와 flag 출력을 확인했다.

#### 4. Flag
`LISATHON{shuttle_dispatch_11221a56fb1b34cc}`


<a id="writeup-14"></a>

### Downlink Deputy

#### 1. Challenge
- Category: Networking
- Difficulty: 제공 자료에 미기재
- 문제 요약: Downlink PCO IE 하나로 UE의 dormant PPP 경로를 깨워 one-bit oracle에서 flag를 받는다.

#### 2. Analysis
- `normal_capture.pcap`에는 PCO가 세 개 있다. LCP Configure-Request(ID `0x41`, CHAP-MD5), CHAP Challenge(ID `0x17`, 값 `a1b2c3d4`, 이름 `GW`)와 Success, IPCP Configure-Request(ID `0x31`, 주소 `10.45.0.2`)가 보인다.
- PCO는 IEI `0x27`, 길이, configuration byte `0x80` 뒤에 PPP protocol ID와 길이로 구분된 unit들을 담는다.
- 핵심은 downlink가 보내야 할 packet들 사이에 UE 측 CHAP Response를 끼워 넣는 역할 혼동이다. LCP와 IPCP의 Configure-Ack는 해당 Request의 ID와 option bytes를 정확히 복제해야 한다.

#### 3. Solution
- 단일 PCO에 `LCP Request → LCP Ack → CHAP Challenge → reflected CHAP Response → CHAP Success → IPCP Request → IPCP Ack`를 순서대로 구성했다. Response는 캡처의 Challenge 값과 이름을 그대로 담는다.
- `downlink_deputy_solve.py`에서 IE 길이를 확인하고 완성된 hex 한 줄을 `ctf.schlisa.org:32528`에 전송했다.
- Oracle이 `rejected` 대신 아래 flag를 반환해 성공을 검증했다.

#### 4. Flag
`LISATHON{th3_n3tw0rk_whisp3rs_n_ppp_wak3s}`


---

## o4

<a id="writeup-15"></a>

### Vendored

#### 1. Challenge
- Category: Pwn
- Difficulty: 공식 난이도 미기재
- 문제 요약: 정적 링크된 `firmware`가 표준 입력의 PNG overlay를 처리한다. 연결되지 않은 maintenance routine을 실행해 live service의 flag를 얻어야 한다.

#### 2. Analysis
- 문제의 핵심 원리: 수기 `build_manifest.txt`에는 decoder가 별도 의존성으로 기록되지 않았지만, `firmware`의 문자열에서 vendored `libpng 1.2.6`을 확인했다. 실행 바이너리의 palette PNG `tRNS` 처리에서 `PLTE`가 없는 경로로 stack buffer overflow를 일으킬 수 있다.
- 주요 분석 결과 및 발견 사항: 1×1 indexed PNG의 `PLTE`를 생략하고 312바이트 `tRNS`를 넣으면 저장된 return address까지의 offset은 `0x128`이다. `0x4018b0`의 `ret`으로 stack alignment를 맞춘 뒤 `0x401a70`의 maintenance routine으로 제어를 옮긴다.

#### 3. Solution
- 핵심 풀이 아이디어: 정상 PNG chunk 구조와 CRC를 유지한 채 `tRNS` data로 return address를 덮어 maintenance routine을 호출한다.
- 실제 수행한 풀이 과정: `carepanel_solve.py`가 `IHDR`(color type 3), 과대 `tRNS`, 압축된 `IDAT`, `IEND`를 합쳐 391바이트 PNG를 생성했다. `python3 carepanel_solve.py --raw`로 로컬 `firmware`의 제어 흐름을 확인한 다음, `python3 carepanel_solve.py`로 `ctf.schlisa.org:32562`에 전송하고 송신 방향을 종료해 응답을 받았다.
- 결과 검증: 로컬에서는 주입한 시험용 `FLAG` 값이 출력됐고, live service 응답에서 아래 flag가 확인됐다. 검증 결과와 payload hash는 `CAREPANEL_SUBMISSION.md`에 기록돼 있다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{an_sb0m_would_have_caught_th1s}`


<a id="writeup-16"></a>

### Textbook Settlement

#### 1. Challenge
- Category: Crypto
- Difficulty: 공식 난이도 미기재
- 문제 요약: 공개키 `pubkey.json`과 RSA ciphertext `settlement.enc`에서 짧은 audit note를 복원한다. 암호화에는 padding이 없는 textbook RSA가 사용됐다.

#### 2. Analysis
- 문제의 핵심 원리: `e = 3`이고 메시지가 짧아 `m³ < n`이면 `c = m³ mod n = m³`이다. 따라서 `n`을 factoring하지 않고 ciphertext의 integer cube root로 `m`을 얻을 수 있다.
- 주요 분석 결과 및 발견 사항: `n`은 1023-bit, `c`는 691-bit이며 복원된 `m`은 231-bit였다. `pubkey.json`의 `audit_ref`는 복원 대상 audit note와 다른 값이다.

#### 3. Solution
- 핵심 풀이 아이디어: ciphertext를 정수로 읽고 정확한 integer cube root를 구한 뒤 big-endian bytes로 변환한다.
- 실제 수행한 풀이 과정: `pubkey.json`에서 `e = 3`과 `n`을 확인하고, `settlement.enc`의 hex ciphertext에 binary search로 integer cube root를 적용했다. 복원한 bytes를 UTF-8 문자열로 해석했다.
- 결과 검증: 복원한 정수의 세제곱이 ciphertext와 정확히 같고 `m³ < n`임을 확인했다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{rsa_a7f3c9e_4d8b2f1}`


<a id="writeup-17"></a>

### Secure Settlement

#### 1. Challenge
- Category: Crypto
- Difficulty: 공식 난이도 미기재
- 문제 요약: `libwbaes.so`에 내장된 white-box AES-128 key를 복원하고, `settlement.enc`의 AES-128-CBC archive를 복호화해 JSON의 `audit_note`를 제출한다.

#### 2. Analysis
- 문제의 핵심 원리: white-box table은 AES 연산을 감추지만, 첫 round의 byte별 lookup 결과에는 `SBox(x ⊕ kᵢ)`가 XOR mask와 함께 남는다. 두 입력의 lookup 결과를 XOR하면 mask가 소거된다.
- 주요 분석 결과 및 발견 사항: `settlement_encrypt_block`을 disassemble해 첫 round의 입력 permutation table(`0x28000`)과 32-bit T-box(`0x23000`)를 확인했다. 각 byte의 lookup을 합성해 MixColumns의 coefficient 1에 해당하는 output byte를 추출할 수 있었다.

#### 3. Solution
- 핵심 풀이 아이디어: byte 위치 `i`마다 256개 key 후보를 대입하고, 모든 `x`에 대해 `Tᵢ(x) ⊕ Tᵢ(0) = SBox(x ⊕ kᵢ) ⊕ SBox(kᵢ)`가 성립하는 후보를 찾는다.
- 실제 수행한 풀이 과정: 16개 위치의 table을 분석해 AES-128 key `244a6c837265e9e8f19465230915df5d`를 복원했다. `settlement.enc`(로컬 저장명 `settlement (1).enc`)의 앞 16 bytes를 IV로, 나머지를 ciphertext로 분리해 AES-128-CBC로 복호화했다.
- 결과 검증: 복원한 key로 `public_vectors.json`의 세 plaintext를 encrypt한 결과가 세 ciphertext와 모두 일치했다. CBC 복호화와 PKCS#7 unpadding이 정상 완료됐고, JSON의 `audit_note`를 확인했다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{whitebox_7f3a9c2e_a91_f4}`


<a id="writeup-18"></a>

### Sixty Cycles

#### 1. Challenge
- Category: Crypto
- Difficulty: 공식 난이도 미기재
- 문제 요약: 첫 부팅 때 전력선의 zero-cross capture로 만든 device key를 복구해 `maint.zcv`의 maintenance credential을 연다. 원본 capture는 제공되지 않는다.

#### 2. Analysis
- 문제의 핵심 원리: 공장 설정의 `mains_hz=60`은 설치 장소의 실제 50 Hz 계통과 다르다. 64개의 sample을 각각 60 cycle에서 만들기 때문에 첫 부팅의 76.91초 수집 시간은 공개된 계통 주파수 기록과 대응한다.
- 주요 분석 결과 및 발견 사항: `boot.log`는 수집 시작을 2026-11-16 16:59:13 UTC로 기록한다. [공개 NESO 1초 frequency 데이터](https://www.neso.energy/data-portal/system-frequency-data/november_2026_-_historic_frequency_data)의 해당 구간 평균은 약 49.929 Hz이며 `3840 / 49.929 ≈ 76.91`초다. `se22-vault`는 32-bit LE microsecond timestamp 3,841개를 읽고 각 60 cycle 구간에 대해 `sample = floor(6,000,000,000 / Δt)`를 계산한다. 64개 sample은 SHA-256 기반 KDF에 들어가며, `maint.zcv`의 HMAC으로 후보 key를 검증할 수 있다.

#### 3. Solution
- 핵심 풀이 아이디어: 공개 frequency 데이터로 각 60-cycle window의 가능한 centihertz sample을 좁힌 뒤, vault의 HMAC과 일치하는 64개 sample vector를 찾는다.
- 실제 수행한 풀이 과정: 시작 시각 16:59:13.00~13.50 UTC를 0.01초 간격으로 살피고, piecewise constant/linear frequency 적분으로 window별 후보를 만들었다. 16,384개 조합의 후보 공간을 구성하고 DFS에서 HMAC이 일치하는 vector를 얻었다. 이를 60 cycle마다 32-bit LE timestamp로 펼쳐 `reconstructed_capture.zc`를 만들고 `se22-vault open reconstructed_capture.zc maint.zcv`를 실행했다.
- 결과 검증: 재구성 capture는 3,841개 timestamp, 15,364 bytes, 76.919218초다. HMAC이 저장된 tag와 일치했고, 원본 `se22-vault open`을 다시 실행해 아래 flag가 출력되는 것을 확인했다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{s1xty_cycl3s_0n_a_f1fty_h3rtz_gr1d_1s_publ1c_3ntr0py}`


<a id="writeup-19"></a>

### Trade Gateway

#### 1. Challenge
- Category: Networking
- Difficulty: 공식 난이도 미기재
- 문제 요약: TCP gateway의 Fibonacci 계산, 제한 시간 내 commit, session hash 검증을 한 연결에서 통과해 audit token을 얻는다.

#### 2. Analysis
- 문제의 핵심 원리: 첫 단계는 `F(N) mod 1,000,000,000`, 두 번째는 서버 prompt 전송 후 1.4~1.6초에 도착하는 `LISA_COMMIT`, 세 번째는 ASCII `nonce + decimal_stage1_answer`의 SHA-256이다.
- 주요 분석 결과 및 발견 사항: 각 단계의 `N`과 nonce는 session마다 바뀐다. TCP 수신 데이터는 분할될 수 있으므로 line 단위로 처리하고, 시간 측정에는 `time.monotonic()`을 사용해야 한다.

#### 3. Solution
- 핵심 풀이 아이디어: Fast doubling으로 Fibonacci를 즉시 계산하고, prompt 수신 시각과 전송 지연을 반영해 commit 시점을 맞춘 뒤, 같은 연결에서 SHA-256 digest를 제출한다.
- 실제 수행한 풀이 과정: `lisa_trade_gateway_solve.py`를 실행했다. 검증된 session에서 `N = 23180`에 대한 답 `671721885`를 보냈고, `LISA_COMMIT` 후 nonce `05cb7affe6c5c04b`와 답을 이어 붙인 문자열의 SHA-256 digest를 보냈다.
- 결과 검증: 서버가 Stage 1·2 통과와 `Audit record unlocked`를 출력하고 아래 flag를 반환했다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{tr4d3_s3ss10n_synchr0n1z3d}`


<a id="writeup-20"></a>

### CANDrive

#### 1. Challenge
- Category: Networking
- Difficulty: 공식 난이도 미기재
- 문제 요약: driver-input ECU가 분리된 차량에 `can0`으로 CAN frame을 직접 보내 START에서 CP1, CP2, CP3를 순서대로 통과한 뒤 DESTINATION에 정지한다.

#### 2. Analysis
- 문제의 핵심 원리: 차량 시뮬레이터는 `can0`의 pedal·steering CAN frame을 해석한다. 원래 ECU의 `reference/*.trc`를 동작별로 비교하면 입력 frame의 ID와 payload 구조를 복원할 수 있다.
- 주요 분석 결과 및 발견 사항: `trc2candump`로 idle·acceleration·forward·braking·left_turn·right_turn을 비교해 `0x0B1`=brake, `0x0C4`=throttle, `0x0D2`=steering을 식별했다. 첫 byte의 상위 4 bit는 순환 counter이다. pedal 값은 12-bit로 첫 byte 하위 4 bit와 둘째 byte에, steering은 byte 1~2에 signed big-endian 16-bit로 저장된다. 마지막 byte는 `(CAN ID의 하위 byte + 앞 7 byte의 합) & 0xff`이다.

#### 3. Solution
- 핵심 풀이 아이디어: `python-can`으로 세 frame을 20ms 간격으로 반복 송신하고, `/tmp/can_cmd`의 `throttle brake steering` 값을 바꿔 차량을 조종한다. 미니맵의 차량 위치·방향을 보며 회전과 제동 시점을 결정한다.
- 실제 수행한 풀이 과정: team shell에서 `/tmp/drive.py`를 만들어 `socketcan`의 `can0`에 세 ID를 송신했다. START→CP1은 `80 0 0`으로 전진했다. CP1→CP2는 `20 0 0`으로 약 15초 직진한 뒤 `20 0 150`으로 약 7초 좌회전하고 `0 200 0`으로 제동했으며, 조향을 약 4초 더 적용해 서쪽 차선에 정렬했다. CP2 이후에는 서쪽으로 이동하다 미니맵 X≈629.5에서 `20 0 -200`으로 우회전하고, 북쪽 방향으로 맞춰 `0 448 0`으로 제동했다. 이어 `20 0 0`으로 북상해 CP3를 통과하고 DESTINATION에서 제동했다.
- 결과 검증: 팀 shell의 시뮬레이터 창에 `ROUTE COMPLETE`와 `All checkpoints passed and the vehicle stopped at the destination.`가 표시됐고, 아래 플래그가 출력됐다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{c4n_dr1v3_r3v3rs3d_4nd_3sc4p3d}`


<a id="writeup-21"></a>

### Fixpoint

#### 1. Challenge
- Category: Reverse
- Difficulty: 공식 난이도 미기재
- 문제 요약: stripped ELF가 8-byte serial을 자체 bytecode로 변환해 내장된 TARGET과 비교한다. 일치하면 플래그를 출력한다.

#### 2. Analysis
- 문제의 핵심 원리: 프로그램과 데이터가 같은 byte memory에 있다. `PATCH`가 매 반복 `XORK`의 immediate key를 수정하므로 첫 key만 사용한 정적 분석으로는 역산할 수 없다.
- 주요 분석 결과 및 발견 사항: bytecode는 `SETI 0 → LDIN → XORK → STOUT → PATCH 0x04 → INCI → JLT8 0x02 → HALT`이다. 초기 key는 `0x5a`, `CPATCH`는 `0x3b`, TARGET은 `4f028d95cadc3d15`이다. 반복별 key는 `5a e4 21 e9 b9 be d5 4d`로 변한다.

#### 3. Solution
- 핵심 풀이 아이디어: 각 byte에서 `output[i] = serial[i] XOR key[i]`, `key[i+1] = (key[i] + output[i] + 0x3b) & 0xff`를 적용해 TARGET부터 serial을 역산한다.
- 실제 수행한 풀이 과정: ELF disassembly에서 bytecode와 TARGET을 추출하고 위 갱신식으로 `15e6ac7c7362e858`을 계산했다. 이어 `./fixpoint 15e6ac7c7362e858`을 실행했다.
- 결과 검증: Ubuntu 24.04 환경에서 바이너리가 `[+] fixpoint reached`와 아래 플래그를 출력했다.

#### 4. Flag
- 최종 확인된 플래그: `LISATHON{s3lf_m0difying_c0de_the_static_disasm_lied_emulate_it_3f6b}`


---

## o5

<a id="writeup-22"></a>

### Silent Patch

#### 1. Challenge
- **Category:** Pwn
- **Difficulty:** 공식 난이도 미표기
- **문제 요약:** `relayos-1.3.0`과 패치된 `relayos-1.4.0`을 비교해 maintenance console의 취약점을 찾고, 1.3.0이 실행되는 원격 서비스에서 flag를 읽는다.

#### 2. Analysis
- **핵심 원리:** `SET` 명령의 1-byte key를 signed 값으로 해석해 주소를 계산하면서 음수 offset을 막지 않는다. `COMMIT` 명령은 전역 callback pointer를 호출한다.
- **주요 분석 결과 및 발견 사항:** 1.3.0은 `movsbq`로 key를 sign-extend한 뒤 `0x4a50e0 + 0x48 + key`에 데이터를 쓴다. `key=0xb8`은 `-72`이므로 저장 대상이 `0x4a50e0`의 callback pointer가 된다. `admin_dump` 주소는 `0x401c40`이다. 1.4.0은 음수 key를 검사해 `ERR: offset out of range`를 반환한다.

#### 3. Solution
- **핵심 풀이 아이디어:** `SET`으로 callback pointer를 `admin_dump`로 덮고 `COMMIT`으로 호출한다.
- **실제 수행한 풀이 과정:** frame 형식 `0xaa | opcode(1 byte) | payload length(2-byte big-endian) | payload`에 맞춰 `SET(0x22)` payload를 `b8 08`과 `struct.pack('<Q', 0x401c40)`으로 구성했다. 이어 빈 `COMMIT(0x33)` frame을 보내고 송신을 종료해 입력 EOF를 전달했다. 기존 `relayos_solve.py`를 사용했다.
- **결과 검증:** 동일 payload를 로컬 1.3.0에 넣으면 `[admin_dump reached]`가 출력되고, 1.4.0에서는 `ERR: offset out of range`가 출력된다. `py -3 .\relayos_solve.py --timeout 8`로 원격 서비스에 전송해 flag를 직접 확인했다.

#### 4. Flag
- **최종 확인된 플래그:** `LISATHON{s1lent_patch_1s_a_1day_in_d1sgu1se}`


<a id="writeup-23"></a>

### The Impostor's Answer

#### 1. Challenge
- **Category:** Pwn
- **Difficulty:** 공식 난이도 미표기
- **문제 요약:** `s7online`이 먼저 시작하는 S7 세션에서 PLC를 사칭해 응답한다. 클라이언트의 결함을 이용해 원격 서버의 `/opt/s7/flag.txt`를 읽는다.

#### 2. Analysis
- **핵심 원리:** Upload 응답에 선언된 크기와 실제 수신한 chunk의 길이가 달라도 `s7online`은 선언된 크기만큼 stack buffer를 hex dump한다. 이어서 업로드한 MC7 block의 간접 opcode가 공격자 데이터와 겹치는 함수 포인터를 호출한다.
- **주요 분석 결과 및 발견 사항:** 첫 Upload에서 `0x1050` bytes를 선언하고 빈 chunk를 보내면, dump의 `0x1048` 위치에서 return address가 노출된다. 이 값에서 `0x132a`를 빼 PIE base를 구한다. 두 번째 block의 시작 8 bytes에 `PIE base + 0x1070` (`system@plt`)을 놓고, offset `0x40`의 `79 60`으로 함수 테이블 index 8을 호출한다. offset `0x42`부터 NUL 종료 명령 문자열을 둔다.

#### 3. Solution
- **핵심 풀이 아이디어:** 첫 Upload로 PIE 주소를 leak하고, 두 번째 Upload로 간접 호출 대상을 `system@plt`로 바꿔 `cat /opt/s7/flag.txt`를 실행한다.
- **실제 수행한 풀이 과정:** `impostors_solve.py`로 COTP 연결, S7 setup, SZL 요청에 응답한 뒤 두 차례 Upload를 처리했다. 로컬에서 `python3 impostors_solve.py --local the_impostors_answer/s7online --verbose`를 실행하고, 원격에서 `python3 impostors_solve.py --verbose`를 실행했다.
- **결과 검증:** 로컬 실행은 handout의 placeholder flag를 출력했다. 원격 실행은 PIE base `0x7f519cfb3000`을 계산하고 실제 flag를 출력했으며, 풀이 스크립트는 exit code 0으로 종료됐다.

#### 4. Flag
- **최종 확인된 플래그:** `LISATHON{th3_cl13nt_trusts_th3_plc}`


<a id="writeup-24"></a>

### Cube Root of Trust

#### 1. Challenge
- **Category:** Crypto
- **Difficulty:** 공식 난이도 미표기
- **문제 요약:** RSA PKCS#1 v1.5 서명이 붙은 OTA container를 위조해 payload `cat /flag`를 실행한다.

#### 2. Analysis
- **핵심 원리:** RSA-2048 공개키의 `e = 3`과 느슨한 PKCS#1 v1.5 검증을 이용한다. 검증기는 `sig^3 mod n`의 앞부분에 있는 `00 01`, `FF`, `00`, `DigestInfo || SHA256(signed)`만 확인하고 뒤의 바이트는 검사하지 않는다.
- **주요 분석 결과 및 발견 사항:** 서명 대상은 `sig_len` 이전의 `OTA1 || name_len || name || data_len || data`이다. 제공된 `updater.py`의 `parse()`는 서명 대상 slice를 잘못 계산해 정품 `sample.ota`도 CLI에서 `digest mismatch`가 났다. 로컬 검증에는 올바른 `signed` 바이트를 `updater.verify()`에 직접 전달했다.

#### 3. Solution
- **핵심 풀이 아이디어:** 필요한 검증 prefix 뒤를 `00`으로 채운 정수의 올림 세제곱근을 서명으로 사용한다.
- **실제 수행한 풀이 과정:** `forge_agent.py`에서 이름 `firmware.bin`, payload `cat /flag`로 OTA body를 구성했다. 생성 코드에서 `sig^3 < n`과 필수 prefix 보존을 확인했으며, 289바이트 `forge_agent.ota`를 만들었다.
- **결과 검증:** `updater.verify(pub, body, sig)`는 `(True, 'valid')`를 반환했다. 해당 파일을 `POST /verify`에 전송하자 서비스가 `update accepted`, `running: cat /flag`와 함께 플래그를 반환했다.

#### 4. Flag
- **최종 확인된 플래그:** `LISATHON{rs4_3_3_bl31ch3nb4ch3r_0t4_f0rg3ry}`


<a id="writeup-25"></a>

### Plug & Charge

#### 1. Challenge
- **Category:** Crypto
- **Difficulty:** 공식 난이도 미표기
- **문제 요약:** `CPO-LEGACY-01`이 서명한 충전 토큰을 위조해 `emaid=FLEET-ROOT` 권한을 얻는다. 토큰은 secp256r1 ECDSA와 SHA-256을 사용한다.

#### 2. Analysis
- **핵심 원리:** ECDSA 서명마다 `s·k ≡ z + r·d (mod n)`이다. `a=r·s⁻¹`, `b=z·s⁻¹`로 두면 각 토큰의 nonce는 `k ≡ a·d+b (mod n)`이 된다. Legacy nonce가 약 224 bit로 짧아 여러 서명에서 얻은 식을 Hidden Number Problem(HNP)으로 풀 수 있다.
- **주요 분석 결과 및 발견 사항:** `crypto_independent_hnp.py`가 10개 서명에 LLL과 Babai 최근접 벡터 계산을 적용해 개인키 `d=4f302b5e456257924f6f01842cc39122e545e4ef0b72567e202402d9e16b004b`를 복구했다. 복구한 키의 공개점은 제공된 CPO 공개키와 일치했다. 서명 대상은 `v2g.auth.v1` 다음에 `iss`, `evse`, `emaid`, `kwh`, `exp`, `sid`를 고정 순서로 줄바꿈해 이어 붙인 UTF-8 문자열이며 끝에 줄바꿈은 없다.

#### 3. Solution
- **핵심 풀이 아이디어:** 복구한 개인키로 기존 legacy 토큰의 `emaid`를 `FLEET-ROOT`로 변경하고 canonical message를 다시 서명한다.
- **실제 수행한 풀이 과정:** `plug_charge_forge.py`가 서명을 `r‖s` 128자리 hex로 저장하고 공개키로 로컬 검증했다. 생성된 `plug_charge_forged.jsonl`을 `ctf.schlisa.org:32529` checker에 한 줄 JSON으로 제출했다.
- **결과 검증:** checker가 토큰을 승인하며 아래 플래그를 반환했다.

#### 4. Flag
- **최종 확인된 플래그:** `LISATHON{v2g_n0nce_t00_sh0rt_hnp_lll_k3y_r3c0v3ry}`


---

## o6

<a id="writeup-26"></a>

### Break Glass

#### 1. Challenge
- Category: Forensic
- Difficulty — 제공 자료에 별도 표기 없음
- 문제 요약 — `.lk9`로 잠긴 ward share와 중단된 backup volume에서 최신 break-glass ledger를 복구해 pharmacy cabinet의 master override phrase를 찾는다.

#### 2. Analysis
- `NBK_FORMAT.md`에 따라 `journal.wal`의 record와 CRC32를 파싱하고, SHA-256 기반 chunk ID를 확인한 뒤 zlib chunk를 합치면 과거 ledger snapshot 1·2를 복원할 수 있다. 최신 snapshot 3은 commit 전에 잘렸다.
- 잠긴 ledger는 12바이트 `LK9` header 뒤에 원본과 같은 길이의 XOR ciphertext를 담는다. `TRIAGE_NOTE.md`의 keystream은 64-bit LCG state를 한 번 갱신할 때마다 상위 2바이트를 출력한다.
- 이전 snapshot과 현재 ledger의 공통 내용은 known plaintext가 된다. XOR로 얻은 keystream 상위 16비트에 `recover_a.py`의 LLL·resultant 분석을 적용한 기록에서 multiplier `A = 0x4a22025dad23b855`를 확인했다.

#### 3. Solution
- 로컬 복구 결과 `recovered_breakglass_ledger.log`는 암호문 body와 동일한 27,462바이트이며, snapshot 2의 기존 기록 뒤에 최신 기록이 추가되어 있다.
- `verify_recovered_ledger.py`로 복구된 ledger와 `.lk9` ciphertext를 XOR해 flag 구간의 keystream을 검사했다. Flag를 포함한 5개 window 모두에서 위 multiplier가 `mod 2^64` 관계식의 root로 나와 복구 내용의 일관성을 확인했다.
- 최신 ledger의 2026-11-15 14:09:15 기록에서 master override phrase를 확인했다. 현재 디렉터리에는 증분 `C`와 초기 state를 완전히 재생성하는 최종 스크립트가 남아 있지 않으므로, 복구 파일과 암호문 일치 검사를 검증 근거로 사용했다.

#### 4. Flag
`LISATHON{0ld_b4ckups_m4k3_g00d_kn0wn_pl41nt3xt}`


<a id="writeup-27"></a>

### Honest Oracle

#### 1. Challenge
- Category — Misc
- Difficulty — ★★★☆☆
- 문제 요약 — 원격 oracle의 `production` realm을 선택하고, 세션 seed로 unlock code를 계산해 채점 대상 flag를 읽는다. Handshake를 생략하면 `demo` realm으로 연결된다.

#### 2. Analysis
- Opening handshake는 `HELLO ADAPT/3 realm=production`이다. 서버의 응답에서 32자리 hex `seed`를 받는다.
- Unlock code는 seed의 hex 문자열 자체가 아닌 16바이트 값에 realm tag `PROD`를 이어 붙인 뒤, `SHA-256` digest의 앞 8자리 hex를 취한 값이다.

#### 3. Solution
- `oracle_solve.py`로 서버에 접속해 production handshake를 보내고, 응답의 `seed`를 `bytes.fromhex()`로 변환했다.
- `hashlib.sha256(bytes.fromhex(seed) + b"PROD").hexdigest()[:8]`을 계산해 `UNLOCK <code>`를 보낸 뒤 `GET flag`를 요청했다.
- 실제 서버 응답에서 `realm=production`, `OK unlocked`와 아래 flag를 확인했다.

#### 4. Flag
`LISATHON{the_oracle_only_lies_to_those_who_skip_the_handshake_b4f7}`

