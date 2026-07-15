# Flow Phản Biện Bảo Mật Cho Bảo Vệ Marcus

Tài liệu này không cố chứng minh Marcus "an toàn tuyệt đối". Mục tiêu là giúp trả lời đúng trọng tâm khi hội đồng xoáy vào:

- dev bị hack;
- trader bị hack;
- backend / database / Redis / Kafka bị hack;
- full compromise;
- vì sao dùng `HMAC-SHA256` thay vì `RSA/ECDSA/Ed25519`;
- hệ thống bảo vệ được gì thật sự, và không bảo vệ được gì.

## Câu mở đầu nên học thuộc

> Em không trả lời bảo mật theo cảm tính. Em tách theo trust boundary: creator, platform, trader-local và exchange. Marcus giảm custody tập trung của exchange API key tại backend, nhưng backend vẫn điều khiển luồng signal đi tới Local Executor. Vì vậy phải tách hai hậu quả: attacker có lấy được credential hay không, và attacker có thể lợi dụng control-plane để gây lệnh thật hay không.

## Flow trả lời 20-30 giây cho mọi câu hỏi bảo mật

1. `Xác định boundary bị compromise`
   - developer account
   - developer machine
   - `bot_secret`
   - trader account
   - trader machine / Local Executor
   - `wsToken`
   - backend
   - database
   - messaging/cache
   - full compromise
2. `Chỉ ra credential nào đã lộ`
   - `bot_secret`
   - `wsToken`
   - exchange API key/secret
   - session/token ứng dụng
3. `Phân biệt cái gì chưa mất ngay`
   - account hack chưa đồng nghĩa exchange key lộ
   - `wsToken` lộ chưa đồng nghĩa exchange key lộ
   - DB leak chưa đồng nghĩa local executor host bị chiếm
4. `Nêu control có thật trong repo và giới hạn của control đó`
   - REST bot ingress có `X-Bot-Api-Key`, `X-Timestamp`, `X-Signature`
   - WebSocket có Bearer `wsToken`; signed handshake HMAC tồn tại nhưng nhánh `subscribe` hiện chưa bắt buộc đi qua nó
   - exchange credential ở local executor, không có bằng chứng nằm ở backend
   - signal / event / audit trail giúp đối soát sau sự cố
5. `Nêu containment đúng boundary`
   - revoke session
   - rotate `bot_secret`
   - rotate `wsToken`
   - revoke exchange API key
   - dừng bot / dừng executor / cô lập backend
   - phân biệt control đã triển khai với biện pháp incident response còn phải vận hành hoặc bổ sung
6. `Kết bằng câu bounded claim`
   - giảm blast radius của việc lộ exchange credential tập trung
   - không đồng nghĩa backend compromise không thể gây giao dịch qua executor
   - không overclaim "trustless" hay "không thể bị hack"

## Bản đồ boundary nên nói thật ngắn

| Boundary | Bí mật chính | Repo hiện cho thấy gì |
| --- | --- | --- |
| Developer / Bot runtime | `apiKey`, `rawSecret`, source chiến lược | SDK ký HMAC để gửi REST signal; HMAC chứng minh possession của shared secret |
| Marcus backend | encrypted `bot_secret`, plaintext `wsToken`, dữ liệu subscription/audit | verify HMAC ingress, route signal, giữ trust anchor và có khả năng gây lệnh gián tiếp qua executor |
| Trader local host | `SYSTEM_WS_TOKEN`, exchange API key/secret, SQLite state | executor tin signal từ backend, giữ key sàn local, đặt lệnh qua CCXT |
| Exchange | credential giao dịch thật | ngoài boundary Marcus |

## Bốn luận điểm gốc cần giữ

1. Marcus là `non-custodial execution`, không phải `trustless`.
2. HMAC bot REST xác thực possession của shared secret tại ingress; nó không phải chữ ký số và không tạo non-repudiation.
3. Backend vẫn là trust anchor của control-plane.
4. Non-custodial giảm rủi ro đánh cắp kho exchange key tập trung, nhưng không ngăn backend/Kafka bị chiếm phát signal độc hại tới executor.

## Bốn implementation gap phải chủ động thừa nhận

| Gap đã xác nhận từ code | Hệ quả đối với lập luận | Cách trả lời an toàn |
| --- | --- | --- |
| HMAC ingress lấy secret theo `apiKey` nhưng use case nhận `botId` từ body mà chưa ràng buộc hai identity | Một credential bot hợp lệ chưa được chứng minh chỉ có thể phát signal cho đúng bot đó | Không claim blast radius theo bot cho đến khi có guard `apiKey -> botId` |
| Kafka consumer deserialize `Signal` rồi broadcast, không verify creator signature | Chiếm quyền ghi topic có thể bypass HMAC ingress và gây signal giả | Xem Kafka compromise là integrity compromise có thể dẫn tới giao dịch thật |
| WebSocket handler còn nhánh `subscribe` chỉ dựa vào Bearer `wsToken` | Signed handshake HMAC chưa phải invariant bắt buộc | Gọi `wsToken` là credential thực tế; HMAC handshake chỉ là control từng phần ở path hiện tại |
| `wsToken` được trả qua API trader và tái sử dụng cho các subscription active của cùng user | Account trader bị chiếm có thể làm lộ token; blast radius không chỉ một subscription | Revoke toàn bộ subscription dùng token cũ rồi phát hành token mới; repo chưa có rotation endpoint chuyên biệt |

> Cách biến gap thành điểm cộng khi bảo vệ: nói rõ đây là kết quả threat-model/code audit, nêu impact và invariant cần bổ sung. Không được trình bày gap như control đã hoàn thiện.

## Flow theo từng sự cố lớn

### 1. Developer account bị hack

**Câu trả lời ngắn:**

> Nếu chỉ mất account trên platform, attacker chủ yếu mở quyền ở lớp ứng dụng. Họ chưa mặc định lấy được exchange API key của trader, và cũng chưa chắc lấy được `bot_secret` nếu secret không nằm trong UI hay session hiện tại.

**Hội đồng thường hỏi tiếp:**

- Vậy có gửi signal giả được không?
- Có sửa bot, subscription, metadata được không?

**Cách trả lời:**

- Có thể nguy hiểm ở governance và thao tác ứng dụng.
- Nhưng account hack khác với machine hack.
- Phải containment bằng khóa session, đổi mật khẩu, revoke token, rà soát log cập nhật bot và lịch sử publish signal.

**Câu chốt:**

> Mất account là mất quyền ứng dụng; mất máy developer mới là mất gốc bí mật phát signal.

### 2. Developer machine bị hack

**Câu trả lời ngắn:**

> Đây là tình huống nặng hơn nhiều, vì attacker có thể lấy source chiến lược, notebook, artifact local, và nếu bot runtime nằm cùng máy thì có thể lộ luôn `bot_secret`.

**Điểm phải nhấn mạnh:**

- có thể mất tài sản trí tuệ;
- có thể mất quyền ký REST signal hợp lệ;
- nhưng chưa mặc định lấy được exchange API key của trader nếu boundary local còn tách.

**Containment nên nói:**

1. dừng bot;
2. rotate `bot_secret`;
3. phát hành lại credential bot;
4. audit signal đã phát trong khoảng nghi ngờ;
5. dựng lại máy sạch.

**Câu chốt:**

> Marcus không cứu được endpoint creator đã bị chiếm quyền; nó chỉ ngăn compromise đó kéo thẳng sang custody tập trung của key trader.

### 3. Trader account bị hack

**Câu trả lời ngắn:**

> Mất account trader trên platform chưa đồng nghĩa attacker đặt lệnh được ngay trên sàn, nếu exchange API key chỉ nằm local trong executor.

**Điểm phải nhấn mạnh:**

- account hack cho phép gọi API quản lý subscription và đọc `wsToken` mà backend trả cho trader;
- attacker có thể chiếm slot WebSocket, nhận signal hoặc gửi dữ liệu control-plane giả trong phạm vi token;
- nhưng quyền đặt lệnh thật vẫn phụ thuộc exchange key local;
- đây chính là chỗ non-custodial execution có giá trị.

**Containment nên nói:**

1. khóa tài khoản;
2. revoke session;
3. hủy toàn bộ subscription đang dùng token cũ rồi phát hành token mới; repo hiện chưa có endpoint rotation chuyên biệt;
4. kiểm tra executor nào đang online;
5. đối soát log subscribe/unsubscribe.

**Câu chốt:**

> Chiếm account trader làm lộ control-plane token theo API hiện tại, nhưng chưa trực tiếp làm lộ exchange key local. Dù vậy, phải coi đây là security incident thật chứ không chỉ là lỗi quản trị phiên.

### 4. Trader machine / Local Executor bị hack

**Câu trả lời ngắn:**

> Đây là một trong các tình huống tệ nhất, vì exchange API key được cố ý giữ ở local host.

**Điểm phải nhấn mạnh:**

- attacker có thể đọc key sàn, `wsToken`, SQLite state;
- có thể can thiệp executor runtime;
- Marcus không được quyền tuyên bố cứu được tài khoản sàn sau khi exchange key đã lộ.

**Containment nên nói:**

1. dừng executor ngay;
2. revoke exchange API key;
3. rotate `wsToken`;
4. đối soát lệnh với exchange;
5. chỉ đưa máy sạch vào lại sau khi phát hành credential mới.

**Câu chốt:**

> Marcus giảm điểm chết tập trung ở backend, nhưng đổi lại trader phải tự bảo vệ máy giữ key của mình.

### 5. `bot_secret` bị lộ

**Câu trả lời ngắn:**

> Khi `bot_secret` lộ, attacker có thể ký REST request như creator ở lớp ingress của backend.

**Điểm phải nhấn mạnh:**

- đây là mất khả năng phân biệt bên nào đang sở hữu shared secret;
- chưa phải tự động mất exchange key;
- code hiện chưa bind `apiKey` đã xác thực với `botId` trong body, nên chưa được claim blast radius chỉ theo bot bị lộ.

**Containment nên nói:**

1. chặn API key/disable bot ở backend;
2. rotate secret và bind credential với đúng `botId`; repo hiện chưa có endpoint rotation chuyên biệt;
3. audit signal history;
4. phát hành credential bot mới.

### 6. `wsToken` bị lộ

**Câu trả lời ngắn:**

> `wsToken` là Bearer credential thực tế của executor control-plane. Lộ nó cho phép attacker chứng minh HMAC vì HMAC handshake dùng cùng token; hơn nữa path `subscribe` hiện chỉ cần Bearer token. Nó vẫn không tự động cho quyền gọi exchange API nếu exchange key chỉ nằm local.

**Điểm phải nhấn mạnh:**

- quyền của `wsToken` khác exchange API key, nhưng không được gọi là vô hại;
- token hiện được tái sử dụng cho các subscription active của cùng trader, không phải token độc lập tuyệt đối cho từng subscription;
- đây là rủi ro mạo danh kết nối, không phải custody risk của tài khoản sàn;
- không được đánh đồng hai loại secret.

**Containment nên nói:**

1. hủy mọi subscription đang dùng token cũ, cắt session và phát hành token mới;
2. cắt WebSocket session;
3. kiểm tra log handshake/heartbeat/ack bất thường.

### 7. Backend bị hack

**Câu trả lời ngắn:**

> Backend là trust anchor của control-plane. Nếu backend bị compromise, attacker không nhất thiết lấy được exchange key nhưng vẫn có thể phát hoặc sửa signal để Local Executor sạch dùng key local đặt lệnh. Vì vậy phải tách `credential custody` khỏi `khả năng gây giao dịch`.

**Điểm phải nhấn mạnh:**

- backend có thể route hoặc phát signal độc hại và gây lệnh thật gián tiếp qua executor;
- có thể đọc dữ liệu nền tảng, sửa log nội bộ, phá integrity control-plane;
- non-custodial vẫn có ý nghĩa chống đánh cắp kho key tập trung, nhưng không phải control chống malicious order từ control-plane.

**Containment nên nói:**

1. dừng phát signal;
2. cô lập backend;
3. rotate `bot_secret`, `wsToken`, session/token liên quan;
4. xem đây là major incident;
5. chỉ khôi phục sau khi audit lại boundary.

### 8. Database bị dump

**Câu trả lời ngắn:**

> DB leak là rất nặng, nhưng phải tách giữa dữ liệu nền tảng bị lộ và exchange credential local của trader.

**Điểm phải nhấn mạnh:**

- repo cho thấy backend lưu encrypted bot secret nhưng lưu `wsToken` dạng plaintext;
- không có bằng chứng backend lưu exchange API key/secret của trader;
- DB-only leak cho attacker token WebSocket dùng được ngay; bot secret chỉ thành raw secret nếu attacker có thêm master key/app runtime để decrypt;
- DB leak không tự lấy exchange key, nhưng token bị lộ vẫn cho phép tấn công control-plane.

**Câu chốt:**

> Em không gọi DB leak là “an toàn”; em chỉ nói rõ nó khác với việc local executor host bị chiếm.

### 9. Redis/Kafka bị lạm dụng

**Câu trả lời ngắn:**

> Khi có tác nhân trái phép can thiệp Redis/Kafka, đó không còn chỉ là lỗi vận hành mà là security incident vì integrity của control-plane bị phá.

**Điểm phải nhấn mạnh:**

- Redis ảnh hưởng idempotency, cache encrypted bot secret, online status và một số routing/cache state; Redis-only compromise không tự giải mã được bot secret nếu thiếu master key;
- Kafka nằm sau HMAC ingress; consumer hiện không verify creator signature mà deserialize rồi broadcast;
- attacker ghi được payload hợp lệ vào topic có thể bypass HMAC ingress và đưa signal giả tới executor. Đây có thể là financial-integrity incident, không chỉ gây nhiễu.

### 10. Full compromise

**Câu trả lời ngắn:**

> “Full compromise” phải được định nghĩa, không dùng như khẩu hiệu. Nếu attacker kiểm soát creator credential, backend/messaging và trader endpoint hoặc exchange credential, các giả định bảo mật cốt lõi đều đã mất.

**Điểm phải nhấn mạnh:**

- attacker có thể vừa giả mạo creator vừa chạm tới exchange key local;
- boundary thiết kế gần như bị xuyên ở cả hai đầu;
- câu trả lời đúng là stop trading, revoke toàn bộ credential, rebuild từ môi trường sạch, đối soát toàn bộ lịch sử.

**Câu chốt:**

> Kiến trúc tốt không đồng nghĩa sống sót sau khi mọi endpoint tin cậy đều đã thất thủ.

## Vì sao dùng HMAC thay vì RSA/ECDSA/Ed25519

### Câu trả lời 15 giây

> Vì prototype hiện giải bài toán creator xác thực vào backend trust anchor. `HMAC-SHA256` phù hợp cho shared-secret verification ở ingress. Nó không tự giải bài toán executor tự verify creator mà không biết secret.

### Câu trả lời 45 giây

> HMAC hợp với yêu cầu hiện tại vì backend là verifier trung tâm, contract đơn giản và dễ tích hợp vào SDK REST. Nó chứng minh request được tạo bởi một bên biết shared secret và phần `timestamp + body` không đổi sau khi ký. Nó không chứng minh danh tính con người, không tạo non-repudiation, không ký HTTP method/path, và backend có thể forge vì backend decrypt được cùng secret. Nếu muốn executor tự verify creator-origin hoặc giảm khả năng backend giả mạo creator, chữ ký số như Ed25519, ECDSA hoặc RSA-PSS là hướng phù hợp hơn.

### Câu trả lời nếu hội đồng chỉ ra gap `apiKey` và `botId`

> Về thiết kế, credential phải được bind với subject mà nó đại diện. Code hiện verify secret theo `X-Bot-Api-Key` nhưng `CaptureSignalUseCase` lại lấy `botId` từ body mà chưa đối chiếu hai giá trị. Vì vậy em xem đây là finding cần sửa bằng authenticated bot context hoặc lookup `apiKey -> botId` trước khi persist; em không dùng HMAC để che một authorization gap.

### Khi nào hội đồng bắt bẻ mạnh nhất

- “Có TLS rồi cần gì HMAC?”
- “Dùng JWT/OAuth cho bot có phải dễ hơn không?”
- “RSA an toàn hơn thì sao không dùng luôn?”
- “HMAC có làm hệ thống trustless không?”

### Cách đáp từng câu

**1. Có TLS rồi cần gì HMAC?**

> TLS bảo vệ tính bí mật và toàn vẹn của kênh truyền tới server. HMAC xác thực possession của bot shared secret trên phần message đã ký. HMAC không mã hóa payload và không thay thế TLS; TLS cũng không tự cấp bot identity ở tầng ứng dụng.

**2. Dùng JWT/OAuth có dễ hơn không?**

> Có thể dễ hơn cho quản lý phiên, nhưng không thay thế mục tiêu verify từng message signal bằng shared secret của bot-runtime hiện tại.

**3. RSA/ECDSA có tốt hơn không?**

> Chữ ký bất đối xứng phù hợp hơn cho public verification đa phía, đặc biệt khi executor cần verify creator-origin mà không biết private key. Đổi lại hệ thống phải quản lý đăng ký public key, key version, rotation và revocation. Không nhất thiết phải có PKI công cộng; backend có thể làm registry, nhưng key lifecycle vẫn là chi phí thật.

**4. HMAC có làm hệ thống trustless không?**

> Không. HMAC xác thực possession của shared secret và tính toàn vẹn phần message đã ký. Backend vẫn giữ secret giải mã được và vẫn là trust anchor của control-plane.

## Bảng so sánh để học thuộc

| Câu hỏi hội đồng | Trả lời mạnh | Điều không được nói |
| --- | --- | --- |
| Vì sao không dùng RSA? | Vì scope hiện tại là backend-trust-anchor verification, chưa phải end-to-end public verification | RSA "thừa", RSA "không an toàn bằng HMAC" |
| HMAC có đủ an toàn không? | Phù hợp cho ingress authentication nếu credential được bind đúng subject; code hiện còn gap `apiKey -> botId` phải thừa nhận | "Đủ cho mọi bài toán chữ ký" |
| Nếu muốn executor tự verify creator thì sao? | Phải đi về hướng asymmetric signature hoặc cơ chế public verification tương đương | "Chỉ cần gửi HMAC xuống local là xong" |
| Có TLS rồi cần gì ký? | TLS bảo vệ transport; HMAC chứng minh possession của bot secret trên phần message được ký | "TLS là đủ" |

## 25 câu hỏi nhanh hội đồng có thể bắn và cách chặn

### Q1. “Dev bị hack thì hệ thống của em coi như xong chứ?”

> Không được nói vậy. Đúng hơn là mất endpoint creator là rất nặng, nhưng chưa mặc định mất exchange key của trader nếu local boundary còn tách.

### Q2. “Trader bị hack thì non-custodial còn ý nghĩa gì?”

> Vẫn có ý nghĩa vì nó giảm custody tập trung ở backend. Nhưng khi local host của trader bị chiếm thì chính trader boundary đã thất thủ.

### Q3. “Backend bị hack thì kiến trúc này còn gì?”

> Còn ý nghĩa ở chỗ attacker không thu được một kho exchange key tập trung. Nhưng control-plane bị phá có thể gửi signal độc hại để executor sạch đặt lệnh, nên custody separation không đồng nghĩa tài khoản trader tránh được thiệt hại.

### Q4. “Lộ `wsToken` có đặt lệnh được luôn không?”

> Token không trực tiếp gọi exchange API, nhưng cho quyền mạo danh executor/control-plane trong phạm vi subscription của trader. Phải revoke nghiêm túc; không được suy từ “không phải exchange key” thành “không gây hậu quả”.

### Q5. “Lộ DB có mất tiền không?”

> Không trả lời cảm tính. Phải hỏi loại dữ liệu nào lộ, có kèm khóa giải mã không, và local executor host có bị chiếm không.

### Q6. “Vậy hệ thống của em chỉ đổi chỗ rủi ro thôi à?”

> Đúng một phần. Marcus tái phân bổ rủi ro từ custody tập trung ở backend sang boundary rõ hơn ở local trader. Đó là quyết định kiến trúc có chủ đích.

### Q7. “Nếu attacker có `bot_secret` nhưng không hiểu chiến lược thì sao?”

> Họ vẫn có thể tạo HMAC hợp lệ. Nghiêm trọng hơn, code hiện chưa bind API key đã xác thực với `botId` trong body, nên chưa được giới hạn hậu quả theo bot trước khi gap đó được sửa.

### Q8. “Nếu attacker hiểu chiến lược nhưng không có `bot_secret` thì sao?”

> Họ có thể sao chép ý tưởng nhưng không tự tạo được HMAC hợp lệ tại REST ingress. Tuy nhiên, đó không phải kết luận cho Kafka/backend compromise vì các path nội bộ hiện không verify creator signature đầu-cuối.

### Q9. “HMAC có chống replay tuyệt đối không?”

> Không. Repo cho thấy timestamp skew và Redis idempotency window, không phải nonce protocol hoàn chỉnh.

### Q10. “Nếu hacker chen giữa đường truyền thì sao?”

> Phải dựa vào TLS cho bảo mật kênh. REST HMAC thêm timestamp skew và Redis duplicate-signature window, nhưng message ký chưa gồm method/path và WS nonce chưa được lưu để chống replay; vì vậy không claim replay-proof tuyệt đối.

### Q11. “Nếu executor nhận trùng signal thì có đặt lệnh hai lần không?”

> Không nên kéo sang crypto; phải nói executor có dedup/state guard, nhưng semantics toàn hệ thống vẫn là at-least-once plus dedup, không phải exactly-once tuyệt đối.

### Q12. “Tại sao không cho backend giữ key cho tiện?”

> Vì như vậy backend thành điểm custody tập trung. Đồ án cố ý tránh điều đó.

### Q13. “Nếu hội đồng yêu cầu một câu duy nhất về security thì sao?”

> Marcus tránh tập trung exchange key tại backend, nhưng backend vẫn là transaction-control trust anchor; non-custodial giảm rủi ro custody chứ không loại bỏ rủi ro lệnh độc hại.

### Q14. “Nếu account trader bị chiếm nhưng máy trader sạch thì sao?”

> API hiện trả `wsToken` cho account trader, nên attacker có thể lấy control-plane credential và chiếm session. Họ chưa trực tiếp có exchange key local, nhưng đây vẫn là sự cố nghiêm trọng phải revoke toàn bộ token/subscription liên quan.

### Q15. “Nếu máy trader bị chiếm nhưng account trader trên platform vẫn an toàn thì sao?”

> Đây vẫn là sự cố rất nặng vì exchange key ở local. Account sạch không cứu được key sàn đã lộ.

### Q16. “Nếu backend biết encrypted bot secret thì có còn an toàn không?”

> Không được nói “an toàn tuyệt đối”. Phải nói đúng rằng DB/app compromise kết hợp có thể làm rủi ro cao hơn.

### Q17. “HMAC có giúp xác nhận signal tốt hay xấu không?”

> Không. HMAC chỉ chứng minh một bên biết shared secret đã tạo MAC cho phần message được ký; nó không chứng minh signal đúng, an toàn hay do một con người cụ thể tạo ra.

### Q18. “Nếu creator cố tình lừa trader thì sao?”

> Đây là governance/trust problem. Marcus thêm audit, evidence, subscription scope; không thể biến creator thành luôn luôn thiện chí.

### Q19. “Nếu hội đồng nói non-custodial nhưng trader vẫn có thể mất tiền thì sao?”

> Đồng ý. Non-custodial không có nghĩa miễn rủi ro, chỉ có nghĩa custody boundary đổi chỗ và backend không giữ key giao dịch tập trung.

### Q20. “Nếu muốn nâng cấp kiến trúc sau này về security thì nâng ở đâu?”

> Ưu tiên bind `apiKey -> botId`, bắt buộc một signed WS handshake và lưu nonce, bảo vệ Kafka bằng ACL/mTLS hoặc signature verification, thêm token/secret rotation, rồi mới nâng creator-origin lên Ed25519/ECDSA/RSA-PSS. Không được giả vờ repo hiện đã có các control đó.

### Q21. “Có nên nói hệ thống chống insider threat không?”

> Chỉ nên nói có trust boundary và audit trail rõ hơn. Không nên tự nhận giải quyết đầy đủ insider threat nếu không có evidence cụ thể.

### Q22. “Có nên nói có HSM/KMS/TEE không?”

> Không, trừ khi có bằng chứng repo/runtime thật. Không được kéo công nghệ đẹp vào để vá câu trả lời.

### Q23. “Nếu đổi sang RSA thì có giải quyết mọi thứ không?”

> Không. Nó giải quyết tốt hơn bài toán public verification, nhưng không xóa rủi ro endpoint compromise hay key lifecycle.

### Q24. “Nếu cả backend và local cùng bị chiếm thì sao?”

> Đó là failure of assumptions. Phải dừng giao dịch và chuyển sang incident recovery, không tranh luận bằng slogan kiến trúc.

### Q25. “Câu nào không bao giờ được nói?”

> “Không thể bị hack”, “có HMAC nên trustless”, “không giữ key ở backend nên an toàn tuyệt đối”, hoặc “bị lộ `wsToken` cũng không sao”.

## Mẫu kết luận 60 giây

> Về bảo mật, Marcus tránh biến backend thành kho exchange key tập trung, nhưng backend vẫn là transaction-control trust anchor vì signal từ backend được executor tin và thực thi. HMAC bot REST chứng minh possession của shared secret trên `timestamp + body`; nó không phải chữ ký đầu-cuối, không tạo non-repudiation và code hiện còn thiếu binding `apiKey -> botId`. WebSocket dùng Bearer `wsToken`; signed handshake tồn tại nhưng chưa bắt buộc ở mọi path. Vì vậy giá trị có thể bảo vệ là custody separation, auditability và threat-boundary clarity, còn backend/Kafka compromise vẫn có thể gây lệnh độc hại. Câu trả lời đúng là nêu rõ control, gap, impact và biện pháp khắc phục, không gọi hệ thống trustless hay an toàn tuyệt đối.

## Nguồn đối chiếu nên nhớ

- `technical-diagram/technical-specs/04-trust-boundary.md` — chỉ dùng cho sơ đồ zone; claim "backend compromise không thể đặt lệnh" trong file này đã lỗi thời so với code path hiện tại
- `technical-diagram/technical-specs/11-ack-handshake-flow.md`
- `technical-diagram/technical-specs/22-hmac-auth.md`
- `technical-diagram/technical-specs/23-credential-ownership.md`
- `bot-framework-python/src/quant_signal_sdk/signing.py`
- `bot-framework-python/src/quant_signal_sdk/_http.py`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/SignalController.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/CaptureSignalUseCase.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/BotSignatureInterceptor.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/crypto/HmacSignatureValidator.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/SignalDispatchKafkaConsumer.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/ExecutorHandshakeInterceptor.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/ExecutorWebSocketHandler.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/SubscribeBotUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/ListMySubscriptionsUseCase.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/UserSubscriptionEntity.java`
- `local-executor-client/src/local_executor/engine.py`
- `local-executor-client/src/local_executor/config.py`
