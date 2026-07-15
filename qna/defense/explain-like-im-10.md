# Ngân hàng 60 câu hỏi ELI10 cho bảo vệ Marcus Trading

Tài liệu này dùng để luyện trả lời nhanh trước hội đồng. Mỗi câu có một ví dụ đời thường dễ nhớ, một lớp giải thích kỹ thuật đúng với hiện trạng repo, và một câu chốt ngắn để kết luận.

Nguyên tắc dùng xuyên suốt:

- Dùng `non-custodial`, không gọi là `trustless`.
- Kafka hiện là thành phần thiết kế có triển khai một phần trong prototype, chưa phải bằng chứng scale production.
- Backtest là bằng chứng nghiên cứu và vận hành pipeline, không bảo đảm lợi nhuận thật.
- Local Executor giảm rủi ro tập trung khóa API, nhưng vẫn phụ thuộc bảo mật máy người dùng.

## Nhóm 1. Bài toán, người dùng và điểm khác biệt của Marcus

### Câu 01 — Marcus giải bài toán gì?

**Loại:** Dự kiến

**Câu hỏi:** Marcus Trading thực ra đang giải bài toán gì, chứ không chỉ là ghép nhiều công nghệ lại với nhau?

**Ví dụ như cho người 10 tuổi:** Hãy tưởng tượng có một bạn nghĩ ra chiến thuật giỏi, một bạn khác có tiền, nhưng hai bạn không muốn đưa chìa khóa hay bí quyết cho nhau. Marcus giống như người giao thông điệp có kiểm tra tên tuổi, chứ không phải người cầm tiền hộ.

**Giải thích đúng kỹ thuật:** Marcus giải bài toán đưa alpha từ notebook/backtest sang môi trường vận hành có ranh giới tin cậy rõ: developer tạo tín hiệu, backend xác thực và điều phối, còn Local Executor của trader mới là nơi giữ API key và đặt lệnh. Điểm chính không phải dashboard, mà là signal contract, audit trail, chống trùng và recovery.

**Câu chốt khi bảo vệ:** Marcus không tồn tại để trưng bày công nghệ; nó tồn tại để phân phối tín hiệu có kiểm soát mà không gom khóa và mã nguồn về một chỗ.

### Câu 02 — Vì sao không dùng copy-trading tập trung?

**Loại:** Dự kiến

**Câu hỏi:** Nếu đã có các nền tảng copy-trading tập trung, tại sao còn phải làm Marcus?

**Ví dụ như cho người 10 tuổi:** Dùng nền tảng tập trung giống như gửi chìa khóa nhà cho một người giữ hộ rồi nhờ họ bật tắt đèn giúp. Marcus giống như chỉ đưa lịch bật đèn, còn chìa khóa vẫn nằm trong nhà bạn.

**Giải thích đúng kỹ thuật:** Nền tảng copy-trading tập trung thường gom quyền thực thi và API key về server trung tâm. Marcus tách quyền đó về Local Executor nên backend không giữ exchange credential của trader. Đổi lại, trader phải vận hành executor cục bộ, tức là an toàn hơn về custody nhưng tốn công vận hành hơn.

**Câu chốt khi bảo vệ:** Khác biệt chính của Marcus là trust boundary, không phải giao diện hay số lượng công nghệ dùng.

### Câu 03 — Trong hệ thống có những ai?

**Loại:** Dự kiến

**Câu hỏi:** Những tác nhân chính trong Marcus là ai và mỗi bên làm gì?

**Ví dụ như cho người 10 tuổi:** Có ba vai: người viết công thức nấu ăn, người chuyển phiếu gọi món và người đứng bếp thật. Nếu trộn cả ba vai vào một người thì vừa nguy hiểm vừa khó kiểm soát.

**Giải thích đúng kỹ thuật:** Ba vùng chính là Developer Zone, Platform Zone và Trader Zone. Developer viết chiến lược, chạy backtest và phát `SignalPayload` qua SDK; backend xác thực HMAC, lưu, định tuyến và ghi audit; trader chạy Local Executor để nhận luồng WebSocket và thực thi qua CCXT bằng khóa API lưu cục bộ.

**Câu chốt khi bảo vệ:** Marcus mạnh vì phân vai rõ, không ép một thành phần vừa nghĩ chiến lược vừa cầm tiền vừa điều phối.

### Câu 04 — Marcus khác bot tự chạy cục bộ ở điểm nào?

**Loại:** Dự kiến

**Câu hỏi:** Nếu trader đã có thể tự chạy bot cục bộ, Marcus thêm giá trị gì?

**Ví dụ như cho người 10 tuổi:** Tự chạy bot cục bộ giống như tự mở quầy bán bánh trước cửa nhà. Marcus giống như có thêm chợ, quầy thông tin và vé vào cửa để nhiều người có thể mua mà bạn không phải phát hết bí quyết làm bánh.

**Giải thích đúng kỹ thuật:** Bot cục bộ giữ được khóa nhưng khó thương mại hóa, khó quản subscription và thiếu lớp bằng chứng cho trader. Marcus bổ sung identity cho bot, signal contract thống nhất, upload backtest để hiển thị trên platform, subscription với `wsToken`, và audit trail từ backend đến executor. Nó không thay thế chiến lược, nó tạo lớp điều phối có thể vận hành.

**Câu chốt khi bảo vệ:** Marcus là lớp trung gian giúp chiến lược đi từ “chạy cho mình” sang “phân phối có kiểm soát cho người khác”.

### Câu 05 — Vì sao nói non-custodial chứ không nói trustless?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao đồ án dùng từ `non-custodial` mà không tự tin gọi là `trustless`?

**Ví dụ như cho người 10 tuổi:** Bạn vẫn phải tin người đưa thư không sửa thư, nhưng ít nhất người đó không cầm ví tiền của bạn. “Không cầm ví” khác với “không cần tin ai”.

**Giải thích đúng kỹ thuật:** Marcus không giữ exchange API key của trader nên đúng là `non-custodial execution`. Nhưng hệ thống vẫn có nhiều điểm phải tin cậy có điều kiện: backend phải xác thực đúng, SDK phải ký đúng, executor phải chạy trên máy không bị nhiễm mã độc. Vì vậy gọi `trustless` sẽ là overclaim.

**Câu chốt khi bảo vệ:** Đồ án giảm rủi ro tập trung về custody, chứ không xóa bỏ hoàn toàn nhu cầu tin cậy.

### Câu 06 — Nếu bỏ platform thì sao?

**Loại:** Dự kiến

**Câu hỏi:** Nếu bỏ hẳn backend platform, chỉ để developer nói chuyện trực tiếp với trader, điều gì xảy ra?

**Ví dụ như cho người 10 tuổi:** Khi không có trường học, từng phụ huynh phải tự gọi từng giáo viên, tự giữ sổ điểm và tự kiểm tra xem ai học môn nào. Làm được, nhưng rất rối và khó mở rộng.

**Giải thích đúng kỹ thuật:** Về lý thuyết hệ thống vẫn có thể tồn tại nếu developer tự phân phối tín hiệu cho trader. Nhưng lúc đó phải tự xây identity, subscription, signal history, audit, backtest publishing, và cơ chế route đúng người nghe. Marcus gom phần điều phối đó vào platform, còn vẫn giữ source code và exchange key ở hai đầu.

**Câu chốt khi bảo vệ:** Bỏ platform không làm ý tưởng chết ngay, nhưng làm mất lớp tổ chức giúp hệ thống vận hành như một sản phẩm.

### Câu 07 — Bằng chứng nào cho thấy Marcus đưa alpha ra khỏi notebook?

**Loại:** Bất ngờ

**Câu hỏi:** Hội đồng có thể hỏi: “Nói hay vậy thôi, bằng chứng nào cho thấy alpha thật sự đi ra khỏi notebook?”

**Ví dụ như cho người 10 tuổi:** Không thể nói “con biết nấu ăn” chỉ vì có công thức trong vở. Phải có món đã nấu, ảnh bếp, người nhận món và biên lai giao hàng.

**Giải thích đúng kỹ thuật:** Bằng chứng ở repo đi theo chuỗi: strategy và backtest artifact ở phía SDK, upload report lên backend, publish signed signal, rồi demo runbook kiểm chứng signal đi đến Local Executor và để lại dấu vết ở cả backend lẫn SQLite local. Nghĩa là alpha không dừng ở nghiên cứu; nó đi qua contract, transport và execution path có audit.

**Câu chốt khi bảo vệ:** Điểm mạnh của Marcus là biến tín hiệu nghiên cứu thành luồng vận hành có thể kiểm tra lại, không chỉ dừng ở file backtest.

## Nhóm 2. Kiến trúc tổng thể, tác nhân, ranh giới tin cậy và luồng end-to-end

### Câu 08 — Vì sao phải tách SDK, Backend và Local Executor?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao không gộp cả SDK, backend và executor vào một chương trình cho gọn?

**Ví dụ như cho người 10 tuổi:** Một bạn viết bài, một cô giáo chấm bài và một người đưa bài đi phát là ba việc khác nhau. Gộp hết lại vào một người thì tiện lúc đầu nhưng rủi ro và khó kiểm soát khi đông người.

**Giải thích đúng kỹ thuật:** SDK nằm ở máy developer để chuẩn hóa và ký tín hiệu. Backend nằm ở server để xác thực, lưu, phân phối và quản lý subscription. Local Executor nằm ở máy trader để giữ exchange credential và đặt lệnh. Việc tách runtime giữ cho source code chiến lược và API key không phải rời khỏi vùng kiểm soát của chủ sở hữu.

**Câu chốt khi bảo vệ:** Tách ba runtime là quyết định kiến trúc để bảo vệ trust boundary, không phải chỉ để “đẹp sơ đồ”.

### Câu 09 — Luồng end-to-end đi như thế nào?

**Loại:** Dự kiến

**Câu hỏi:** Từ lúc chiến lược tạo tín hiệu đến lúc sàn nhận lệnh thì Marcus đi những bước nào?

**Ví dụ như cho người 10 tuổi:** Giống như viết thư, niêm phong thư, bưu điện nhận thư, đưa đúng bưu tá, rồi người nhận mới mở ra và làm việc. Mỗi chặng đều để lại dấu vết.

**Giải thích đúng kỹ thuật:** Strategy tạo `SignalPayload`, SDK ký HMAC với `X-Bot-Api-Key`, `X-Timestamp`, `X-Signature`, backend xác thực rồi persist signal, sau đó publish vào luồng dispatch và broadcast qua WebSocket tới executor đã đăng ký. Executor nhận frame, dùng CCXT đặt lệnh, lưu state vào SQLite và gửi ACK hoặc execution event ngược về backend.

**Câu chốt khi bảo vệ:** Đây là một pipeline kín từ signal đến audit, không phải chỉ là một cú gọi API rồi hy vọng mọi thứ ổn.

### Câu 10 — Ai là bên khởi tạo WebSocket?

**Loại:** Dự kiến

**Câu hỏi:** Kết nối WebSocket giữa backend và executor do ai chủ động mở?

**Ví dụ như cho người 10 tuổi:** Không phải trường học gọi ngược vào máy tính trong nhà từng học sinh; chính học sinh mở lớp online rồi vào phòng đúng của mình.

**Giải thích đúng kỹ thuật:** Local Executor ở máy trader là phía chủ động mở kết nối `ws://.../ws/executor` hoặc endpoint tương đương, gửi `Authorization: Bearer <wsToken>` và frame handshake. Backend chỉ xác thực rồi giữ session. Cách này hợp lý vì máy trader thường ở sau NAT hoặc mạng cá nhân, backend không nên chủ động “đột nhập” ngược vào máy local.

**Câu chốt khi bảo vệ:** Trader-side executor là bên quay số trước; backend là bên nhận và kiểm tra danh tính kết nối.

### Câu 11 — Tại sao dùng WebSocket thay vì polling?

**Loại:** Dự kiến

**Câu hỏi:** Vì sao backend gửi tín hiệu cho executor bằng WebSocket mà không để executor polling định kỳ?

**Ví dụ như cho người 10 tuổi:** Polling giống như cứ 5 giây lại chạy ra hòm thư xem có thư không. WebSocket giống như có chuông cửa, khi có thư thì người đưa thư bấm chuông ngay.

**Giải thích đúng kỹ thuật:** Executor cần kênh hai chiều khá liên tục để nhận signal gần thời gian thực, gửi ACK, heartbeat và frame điều khiển. WebSocket phù hợp hơn polling vì giảm số lần hỏi vô ích và cho phép backend biết session nào đang sống. Tuy vậy, WebSocket không tự mang lại exactly-once; nó vẫn cần dedup, heartbeat và recovery bổ trợ.

**Câu chốt khi bảo vệ:** WebSocket được chọn vì delivery semantics phù hợp hơn, không phải vì nó “hiện đại hơn” polling.

### Câu 12 — PostgreSQL và Redis khác nhau ở đâu?

**Loại:** Dự kiến

**Câu hỏi:** Cùng là nơi lưu dữ liệu, vậy PostgreSQL và Redis trong Marcus làm khác nhau chỗ nào?

**Ví dụ như cho người 10 tuổi:** PostgreSQL giống quyển sổ đóng dấu để lưu lâu dài, còn Redis giống tờ giấy nhớ dán trên bàn để tra rất nhanh rồi thay đổi liên tục.

**Giải thích đúng kỹ thuật:** PostgreSQL là nguồn sự thật bền vững cho signal, subscription, backtest run và nhiều bảng nghiệp vụ khác. Redis phục vụ các tác vụ nóng như idempotency window theo chữ ký, trạng thái online của executor và một số routing/cache nhanh. Nếu Redis mất, lớp bảo vệ đầu tiên suy yếu; nếu PostgreSQL mất, nền sự thật bền vững bị đứt.

**Câu chốt khi bảo vệ:** PostgreSQL giữ “sự thật lâu dài”, Redis giữ “quyết định nhanh tại thời điểm runtime”.

### Câu 13 — Kafka để làm gì?

**Loại:** Dự kiến

**Câu hỏi:** Kafka xuất hiện trong kiến trúc để giải quyết việc gì?

**Ví dụ như cho người 10 tuổi:** Hãy hình dung bưu điện có băng chuyền ở giữa. Người nhận thư không cần đứng chờ từng bưu tá; thư được đặt lên băng chuyền rồi nhiều khâu sau đọc tiếp.

**Giải thích đúng kỹ thuật:** Kafka tách signal ingestion khỏi fanout tới executor. Backend có thể ghi nhận tín hiệu rồi publish vào topic `trading-signals`, còn consumer như `SignalDispatchKafkaConsumer` đọc và đẩy tiếp qua WebSocket. Điều này tốt cho việc đệm, tách trách nhiệm và mở đường scale, nhưng trong prototype Kafka được ghi rõ là optional/partial chứ chưa nên được nói như bằng chứng production scale.

**Câu chốt khi bảo vệ:** Kafka ở đây là lớp decouple cho dispatch, không phải món trang trí kiến trúc.

### Câu 14 — Nếu bỏ Kafka thì điều gì xảy ra?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu không dùng Kafka nữa thì Marcus còn chạy được không?

**Ví dụ như cho người 10 tuổi:** Bỏ băng chuyền trong bưu điện thì nhân viên vẫn có thể chuyền tay từng thư, nhưng lúc đông sẽ dễ ùn và khó tách việc hơn.

**Giải thích đúng kỹ thuật:** Có hai mức trả lời trung thực. Ở mức ý tưởng hệ thống, vẫn có thể route signal trực tiếp từ backend sang WebSocket nếu luồng đó được cấu hình. Nhưng nếu bám theo đường strict `persist -> publish Kafka -> consumer -> WebSocket`, mất Kafka sẽ làm khâu fanout bị nghẽn dù signal có thể đã được persist. Vì vậy Kafka không phải bản chất duy nhất của hệ thống, nhưng bỏ nó làm mất lợi thế decouple.

**Câu chốt khi bảo vệ:** Không có Kafka hệ thống chưa chết ngay, nhưng mất lớp tách ingestion khỏi broadcast và khó nói chuyện mở rộng một cách nghiêm túc.

### Câu 15 — Ranh giới tin cậy nằm ở đâu?

**Loại:** Dự kiến

**Câu hỏi:** Nếu phải vẽ trust boundary của Marcus trong một phút, em sẽ vẽ thế nào?

**Ví dụ như cho người 10 tuổi:** Giống như có ba căn phòng: phòng người nghĩ chiến thuật, phòng người chuyển giấy và phòng người cầm chìa khóa két. Điều quan trọng là đồ vật nào không được phép đi qua sai cửa.

**Giải thích đúng kỹ thuật:** Developer giữ strategy code, `BOT_API_KEY` và signer secret của bot. Platform giữ persistence, routing, `wsToken` của subscription và encrypted bot secret phục vụ xác thực. Trader giữ exchange credential và chạy executor local. Điểm quan trọng là exchange key không sang backend, còn source code chiến lược không cần đưa cho trader hay platform.

**Câu chốt khi bảo vệ:** Marcus được bảo vệ trước hết bằng cách chia quyền sở hữu dữ liệu và quyền thực thi thành ba vùng riêng.

## Nhóm 3. SDK, Signal Contract, xác thực và backtest upload

### Câu 16 — Signal Contract là gì?

**Loại:** Dự kiến

**Câu hỏi:** “Signal Contract” trong Marcus là gì và tại sao phải nhắc nó nhiều như vậy?

**Ví dụ như cho người 10 tuổi:** Nó giống mẫu đơn chung của cả trường. Dù thầy cô khác nhau, ai điền đúng mẫu thì người nhận đều hiểu cần làm gì.

**Giải thích đúng kỹ thuật:** Signal Contract là tập schema, enum và quy ước serialization để Python SDK và Java backend hiểu cùng một “ý định giao dịch”. `SignalPayload`, translator và model validation bảo đảm bên phát và bên nhận không diễn giải cùng một tín hiệu theo hai cách khác nhau. Nếu contract trôi lệch, lỗi không nằm ở chiến lược mà nằm ở biên giao tiếp.

**Câu chốt khi bảo vệ:** Contract quan trọng vì nó là cái giữ cho alpha không méo khi đi qua nhiều runtime khác nhau.

### Câu 17 — SDK làm gì ngoài việc gọi HTTP?

**Loại:** Dự kiến

**Câu hỏi:** SDK có thực sự cần thiết không, hay chỉ là một lớp bọc đẹp quanh HTTP request?

**Ví dụ như cho người 10 tuổi:** Nó không chỉ là cái bút để viết thư, mà còn là người kiểm lỗi chính tả, đóng dấu ngày tháng và bỏ thư vào phong bì đúng chuẩn.

**Giải thích đúng kỹ thuật:** SDK chuẩn hóa `SignalPayload`, serialize theo canonical JSON, ký HMAC, gắn headers chuẩn, hỗ trợ upload backtest, và giữ sự đồng bộ contract bằng test fixtures. Nó còn tách backtest, dry-run sync và telemetry thành các nhánh có ý nghĩa nghiệp vụ khác nhau. Nói cách khác, SDK giúp developer không phải tự dựng mọi quy tắc giao tiếp từ đầu.

**Câu chốt khi bảo vệ:** SDK là contract runtime cho developer, không chỉ là tiện ích gọi API.

### Câu 18 — Nếu không có SDK thì điều gì xảy ra?

**Loại:** Dự kiến

**Câu hỏi:** Nếu bỏ SDK, hệ thống có còn tồn tại được không?

**Ví dụ như cho người 10 tuổi:** Vẫn có thể gửi thư nếu không có mẫu chuẩn, nhưng mỗi người sẽ tự gấp phong bì, tự ghi địa chỉ, tự dán tem và rất dễ gửi sai hoặc người nhận hiểu nhầm.

**Giải thích đúng kỹ thuật:** Hệ thống vẫn có thể tồn tại nếu developer tự viết client riêng. Nhưng khi đó họ phải tự xử lý schema, canonical JSON, HMAC, timestamp, headers, retry, upload backtest và các contract batch/live liên quan. Chi phí lớn nhất không phải vài dòng code thêm, mà là nguy cơ contract drift giữa Python phía bot và Java phía backend.

**Câu chốt khi bảo vệ:** Không có SDK thì hệ thống chưa chết, nhưng rủi ro lệch hợp đồng tăng mạnh và chi phí tích hợp đội lên đáng kể.

### Câu 19 — Vì sao dùng HMAC với ba header?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao tín hiệu từ bot phải đi kèm `X-Bot-Api-Key`, `X-Timestamp` và `X-Signature`?

**Ví dụ như cho người 10 tuổi:** Giống như thư có tên người gửi, giờ gửi và con dấu niêm phong. Thiếu một thứ thì người nhận khó biết thư thật hay giả.

**Giải thích đúng kỹ thuật:** Backend cần biết bot nào gửi request, request được tạo lúc nào và nội dung có bị sửa trên đường đi hay không. SDK tạo canonical body rồi tính HMAC-SHA256 trên `timestamp + "\n" + payload`. Backend lấy secret theo API key, kiểm tra skew thời gian, recompute chữ ký và so sánh an toàn. Ba header này làm việc cùng nhau, không phải ba món rời rạc.

**Câu chốt khi bảo vệ:** Mục tiêu của HMAC là xác thực nguồn và toàn vẹn nội dung, chứ không phải “mã hóa toàn hệ thống”.

### Câu 20 — Nếu đồng hồ bị lệch khi ký HMAC thì sao?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu máy developer lệch giờ, tín hiệu có thể bị hỏng như thế nào?

**Ví dụ như cho người 10 tuổi:** Bạn đến lớp với giấy xin phép ghi ngày mai hoặc ngày hôm qua quá xa, cô giáo sẽ nghi tờ giấy không hợp lệ dù chữ ký có giống bố mẹ thật.

**Giải thích đúng kỹ thuật:** `BotSignatureInterceptor` không chỉ kiểm chữ ký mà còn áp timestamp skew window. Nếu `X-Timestamp` lệch quá ngưỡng, request bị coi là không hợp lệ dù secret đúng. Điều này giúp giảm replay attack, nhưng cũng có nghĩa là đồng hồ máy bot cần tương đối chuẩn. Nói ngắn gọn: ký đúng mà sai giờ vẫn bị từ chối.

**Câu chốt khi bảo vệ:** HMAC ở Marcus gắn với thời gian; vì vậy đúng secret chưa đủ, đồng hồ cũng phải đủ đúng.

### Câu 21 — Vì sao schema phải chặt?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao Marcus không cho bot gửi “JSON nào cũng được”, rồi backend tự đoán?

**Ví dụ như cho người 10 tuổi:** Nếu một bạn ghi “3 lon sữa”, bạn khác ghi “3”, còn bạn khác ghi “ba ít thôi”, người giao hàng sẽ bắt đầu đoán mò và lỗi sẽ xảy ra.

**Giải thích đúng kỹ thuật:** Schema chặt giữ cho các trường như `signal_id`, symbol, action, market type và execution policy có ý nghĩa thống nhất xuyên SDK, backend và executor. Pydantic ở SDK và validation ở backend là hai lớp chặn giúp lỗi bị bắt ở biên thay vì chui sâu vào runtime. Chấp nhận JSON mơ hồ sẽ làm contract mất giá trị.

**Câu chốt khi bảo vệ:** Schema strict là cách rẻ nhất để ngăn hệ thống thông minh biến thành hệ thống đoán mò.

### Câu 22 — Nếu creator gửi signal xấu hoặc sai schema thì sao?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu creator gửi signal lỗi hoặc cố tình gửi signal tệ, hệ thống có tự bảo vệ được trader không?

**Ví dụ như cho người 10 tuổi:** Có hai kiểu xấu: nộp sai mẫu đơn thì bị trả về ngay; còn nộp đúng mẫu nhưng nội dung là lời khuyên tệ thì hệ thống phát hiện khó hơn.

**Giải thích đúng kỹ thuật:** Nếu sai schema, sai header hay sai HMAC thì backend chặn ở ingress. Nhưng nếu signal hợp lệ về mặt kỹ thuật mà tệ về mặt kinh tế, Marcus không thể thần kỳ biết đó là chiến lược xấu. Hệ thống chỉ bảo đảm bot có danh tính, tín hiệu có dấu vết, trader có evidence và có thể chạy dry-run hay đặt giới hạn cục bộ. Nó không chứng minh alpha là đúng.

**Câu chốt khi bảo vệ:** Marcus xác thực “ai gửi và gửi cái gì”, không thể thay trader xác thực “ý tưởng đó có kiếm tiền không”.

### Câu 23 — Upload backtest để làm gì?

**Loại:** Dự kiến

**Câu hỏi:** Vì sao backtest không để ở file local là đủ, còn phải upload lên backend?

**Ví dụ như cho người 10 tuổi:** Có bài kiểm tra tốt mà chỉ cất trong ngăn bàn thì người khác không xem được. Upload giống như dán bảng điểm lên bảng tin để người cần xem có thể so sánh.

**Giải thích đúng kỹ thuật:** Upload backtest đưa `BacktestReport` từ artifact local thành dữ liệu lịch sử trên platform, để leaderboard và bot detail có thể dùng. SDK có `BacktestUploadClient`, còn backend có `UploadBotBacktestResultUseCase` và bảng `bot_backtest_runs` cùng lịch sử equity/trades. Điều này tách bằng chứng nghiên cứu khỏi máy developer.

**Câu chốt khi bảo vệ:** Backtest upload biến evidence cá nhân thành evidence nền tảng mà trader có thể đọc được.

### Câu 24 — Vì sao backtest upload tách khỏi live dry-run?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao Marcus không trộn dữ liệu backtest với dữ liệu live dry-run thành một đường đồng bộ duy nhất?

**Ví dụ như cho người 10 tuổi:** Điểm kiểm tra cũ và điểm đang làm bài trực tiếp đều là điểm, nhưng một cái là hồ sơ lịch sử còn một cái là trạng thái đang diễn ra. Trộn chúng vào một sổ sẽ rất dễ hiểu sai.

**Giải thích đúng kỹ thuật:** SDK và backend tách rõ historical backtest upload với live dry-run sync vì semantics khác nhau. Backtest là batch lịch sử dùng cho hiển thị và phân tích. Dry-run sync là trạng thái vận hành gần thời gian thực. Repo còn ghi rõ telemetry cũng không nên tái sử dụng payload của dry-run. Tách đường đi giúp số liệu không bị nhập nhằng.

**Câu chốt khi bảo vệ:** Tách backtest khỏi dry-run là tách “bằng chứng lịch sử” khỏi “trạng thái vận hành”.

## Nhóm 4. Backend, lưu trước–phát sau, Kafka, Redis và WebSocket

### Câu 25 — Persist-first là gì?

**Loại:** Dự kiến

**Câu hỏi:** Khi nói backend làm theo kiểu `persist-first`, chính xác là đang nói điều gì?

**Ví dụ như cho người 10 tuổi:** Giống như bưu điện phải đóng dấu nhận thư vào sổ trước, rồi mới chuyển lên băng chuyền. Không ai muốn thư đi rồi mới nhớ ra chưa ghi nhận.

**Giải thích đúng kỹ thuật:** Ở đường chính, backend xác thực bot, kiểm duplicate, rồi persist signal trước khi phát tiếp ra luồng dispatch. `CaptureSignalUseCase` thể hiện rõ tinh thần đó: không coi WebSocket client nhanh hay chậm là điều kiện để signal “được tồn tại”. Persist-first tạo nền cho audit, retry và lịch sử.

**Câu chốt khi bảo vệ:** Marcus không gửi trước rồi cầu may; nó ghi nhận trước để mọi bước sau đều có điểm bám.

### Câu 26 — Vì sao phải lưu trước rồi mới phát?

**Loại:** Dự kiến

**Câu hỏi:** Nếu phát signal ngay cho nhanh rồi mới lưu sau thì có vấn đề gì?

**Ví dụ như cho người 10 tuổi:** Nếu người giao hàng phóng xe đi luôn mà chưa quét mã kiện, sau đó mất hàng thì không ai biết kiện đó từng tồn tại.

**Giải thích đúng kỹ thuật:** Phát trước, lưu sau nghe nhanh nhưng làm yếu audit trail và khiến recovery khó hơn. Nếu WebSocket hay consumer có vấn đề, hệ thống có thể mất bằng chứng rằng signal từng vào backend. Persist-first giúp signal có identity bền vững từ sớm, rồi Kafka/WebSocket chỉ là lớp phân phối tiếp theo.

**Câu chốt khi bảo vệ:** Lưu trước–phát sau là quyết định về reliability semantics, không phải thói quen coding.

### Câu 27 — Duplicate signal bị chặn ở đâu?

**Loại:** Dự kiến

**Câu hỏi:** Nếu cùng một tín hiệu bị gửi hai lần thì Marcus chặn ở những lớp nào?

**Ví dụ như cho người 10 tuổi:** Một vé xem phim giả có thể bị chặn ở cổng ngoài, cổng soát vé và cả ghế ngồi. Không nên đặt niềm tin vào đúng một cánh cửa.

**Giải thích đúng kỹ thuật:** Backend dùng Redis replay window theo chữ ký để chặn lặp ngắn hạn và DB unique `signal_id` để chặn trùng logic bền vững. Ở local executor còn có `execution_signals.signal_id`, `execution_events.event_id` và kiểm tra sequence để chặn lặp do retry, reconnect hoặc replay. Vì vậy đây là mô hình nhiều hàng rào, không phải một hàng rào duy nhất.

**Câu chốt khi bảo vệ:** Marcus chống duplicate theo lớp, không đặt cược vào một check duy nhất ở ingress.

### Câu 28 — Nếu Redis, Kafka hoặc WebSocket hỏng thì sao?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu một trong các thành phần nóng của backend hỏng, hệ thống còn đứng được đến đâu?

**Ví dụ như cho người 10 tuổi:** Một sân bay có quầy check-in, băng chuyền và cổng lên máy bay. Hỏng mỗi chỗ sẽ làm hành trình đứt ở đoạn khác nhau, chứ không phải mọi lỗi đều giống nhau.

**Giải thích đúng kỹ thuật:** Redis hỏng có thể làm lớp idempotency/runtime guard suy giảm và thậm chí khiến ingress trả lỗi thay vì nhận request. Kafka hỏng có thể làm fanout toàn cục tắc nếu đường đang dùng phụ thuộc consumer dispatch. WebSocket hỏng làm delivery live tới executor dừng, nhưng signal đã persist vẫn còn cho audit hoặc recovery path. Điều quan trọng là phân biệt “persist được chưa” với “đã giao live chưa”.

**Câu chốt khi bảo vệ:** Backend không có nút thần kỳ chống mọi lỗi; mỗi lớp hỏng sẽ làm hỏng một phần semantics khác nhau.

### Câu 29 — Redis để làm gì ngoài cache?

**Loại:** Dự kiến

**Câu hỏi:** Nhiều người nghe Redis là nghĩ tới cache. Trong Marcus nó còn làm gì?

**Ví dụ như cho người 10 tuổi:** Redis ở đây không chỉ là tủ lạnh cất đồ, mà còn là bảng trắng ghi ai đang online và tờ giấy nhớ “vé này vừa quét rồi”.

**Giải thích đúng kỹ thuật:** Redis phục vụ replay/idempotency key cho signed request, TTL trạng thái online của executor theo `wsToken`, và một số routing/session lookup nhanh trong backend. Đây là dữ liệu nóng cần đọc ghi rất nhanh và chấp nhận tính chất runtime nhiều hơn là lưu trữ lịch sử. Vì thế gọi Redis đơn thuần là “cache” là chưa đủ.

**Câu chốt khi bảo vệ:** Redis trong Marcus là lớp runtime coordination nhanh, không chỉ là bộ nhớ đệm.

### Câu 30 — Nếu mất Kafka thì signal mất luôn không?

**Loại:** Dự kiến

**Câu hỏi:** Khi Kafka rớt, có phải tín hiệu biến mất hoàn toàn?

**Ví dụ như cho người 10 tuổi:** Nếu băng chuyền gãy thì bưu kiện chưa chắc biến mất; có thể nó vẫn nằm ở quầy nhận nhưng chưa đi tiếp được.

**Giải thích đúng kỹ thuật:** Theo tinh thần persist-first, signal có thể đã được ghi vào DB trước khi đụng tới khâu fanout. Vì vậy mất Kafka không đồng nghĩa signal chưa từng tồn tại. Tuy nhiên, nếu đường dispatch đang phụ thuộc Kafka consumer, luồng broadcast live sang executor có thể bị chậm hoặc dừng. Prototype cũng ghi Kafka là optional/partial, nên phải nói effect phụ thuộc route thực tế.

**Câu chốt khi bảo vệ:** Mất Kafka không nhất thiết làm mất signal đã persist, nhưng có thể làm mất hoặc trì hoãn live fanout.

### Câu 31 — WebSocket fanout hiện có giới hạn gì?

**Loại:** Bất ngờ

**Câu hỏi:** Hội đồng hỏi sâu hơn: “WebSocket fanout hiện tại có điểm yếu gì nếu scale nhiều pod?”

**Ví dụ như cho người 10 tuổi:** Nếu mỗi lớp học giữ danh sách học sinh của riêng mình trên giấy tay, khi trường có quá nhiều lớp thì việc tìm đúng bạn để giao giấy sẽ dễ lộn xộn hơn là có một sổ chung chuẩn.

**Giải thích đúng kỹ thuật:** `ExecutorSessionRegistry` hiện giữ session trong memory của từng pod và có đoạn broadcast blocking. `ARCHITECTURE_BACKEND.md` còn tự chỉ ra rủi ro multi-pod, phân phối Kafka key không đều và nhu cầu tiến tới distributed session registry. Vì vậy đây là nơi phải nói rõ là hạn chế hiện tại, không nên biến thành claim “đã scale hàng nghìn executor”.

**Câu chốt khi bảo vệ:** Fanout live đã có thật, nhưng kiến trúc scale-out của session registry mới ở mức định hướng cải tiến.

### Câu 32 — ACK và audit trail để làm gì?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao hệ thống phải có ACK và nhiều loại dấu vết sự kiện như vậy?

**Ví dụ như cho người 10 tuổi:** Khi gửi bưu kiện, bạn muốn biết đã giao chưa, giao cho ai và người nhận có ký tên không. Chỉ nói “em gửi rồi” là chưa đủ.

**Giải thích đúng kỹ thuật:** ACK và execution event giúp phân biệt các mốc như signal đã vào backend, đã tới executor, đã được lưu local, đã đặt lệnh hay đã sync lại sau recovery. Backend có raw event/audit path, còn executor có `execution_events`, `execution_acks`, outbound/pending delivery logic trong SQLite. Nhờ vậy có thể trả lời câu hỏi “đứt ở đâu” thay vì chỉ biết “có lỗi”.

**Câu chốt khi bảo vệ:** Audit trail làm cho Marcus có thể giải thích lỗi, chứ không chỉ phát hiện lỗi.

### Câu 33 — Tại sao chưa nên claim production scale?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu ai đó hỏi “đã chứng minh khả năng mở rộng chưa?”, nên trả lời thế nào cho đúng?

**Ví dụ như cho người 10 tuổi:** Có thể em đã thiết kế một chiếc cầu đẹp, nhưng nếu chưa cho xe tải thật chạy qua thì chưa nên nói cây cầu chịu được mọi tải trọng.

**Giải thích đúng kỹ thuật:** Repo có evidence mạnh cho HMAC, persist-first, dedup, WebSocket dispatch và recovery. Nhưng cũng có note rõ Kafka reachability còn vướng trong dev, session registry còn in-memory và chưa có benchmark production-grade đầy đủ. Vì vậy câu đúng là “thiết kế hướng tới mở rộng” hoặc “đã có một số bằng chứng cục bộ”, chứ không phải “đã chứng minh scale lớn”.

**Câu chốt khi bảo vệ:** Trung thực về mức bằng chứng làm câu trả lời mạnh hơn, không làm nó yếu đi.

## Nhóm 5. Local Executor, API key, trạng thái lệnh, chống trùng và phục hồi

### Câu 34 — Local Executor làm gì?

**Loại:** Dự kiến

**Câu hỏi:** Local Executor thực chất là thành phần gì trong Marcus?

**Ví dụ như cho người 10 tuổi:** Nó giống người cầm điều khiển ở nhà. Nhà trường có thể gửi lệnh “bật quạt”, nhưng nút bấm thật nằm ở người đang đứng trong phòng.

**Giải thích đúng kỹ thuật:** Local Executor là runtime Python phía trader, nhận signal hoặc execution instruction qua WebSocket, chuyển nó thành hành động với CCXT, lưu journal vào SQLite và gửi ACK hoặc execution event trở lại backend. Nó được gọi là “blind execution” vì không cần hiểu chiến lược như RSI hay SMA; nó chỉ thực thi đúng contract được gửi sang.

**Câu chốt khi bảo vệ:** Local Executor là nơi quyền thực thi nằm thật, nên nó là trung tâm của trust boundary trader-side.

### Câu 35 — Vì sao API key phải giữ local?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao không lưu exchange API key ở backend cho tiện vận hành?

**Ví dụ như cho người 10 tuổi:** Để người khác giữ hộ mật khẩu két thì tiện thật, nhưng nếu kho đó bị lộ thì tất cả két cùng nguy hiểm một lúc.

**Giải thích đúng kỹ thuật:** Giữ API key ở local giúp Marcus không trở thành điểm tập trung custody và không phải gánh rủi ro hàng loạt nếu server trung tâm bị xâm nhập. Điều này phù hợp với claim `non-custodial execution`. Đổi lại, trader phải bảo vệ máy của mình, dùng key không có quyền rút tiền và chấp nhận trách nhiệm vận hành executor.

**Câu chốt khi bảo vệ:** Giữ key local là quyết định về risk boundary, không phải quyết định vì backend “không làm được”.

### Câu 36 — Nếu API key local bị lộ thì sao?

**Loại:** Bất ngờ

**Câu hỏi:** Nói key local an toàn hơn, nhưng nếu máy trader dính mã độc thì có khác gì?

**Ví dụ như cho người 10 tuổi:** Cất chìa khóa trong nhà tốt hơn giao cho người lạ giữ, nhưng nếu cửa nhà bị phá thì chìa khóa vẫn có thể bị lấy.

**Giải thích đúng kỹ thuật:** Marcus không hứa an toàn tuyệt đối. Nếu key local bị lộ, trader vẫn phải revoke hoặc rotate key ngay, và tốt nhất dùng key không có quyền withdrawal. Giá trị của Marcus là giảm blast radius tập trung ở platform, chứ không xóa rủi ro endpoint compromise trên máy trader. Vì vậy phải nói rõ đây là giảm rủi ro, không phải triệt tiêu rủi ro.

**Câu chốt khi bảo vệ:** Local key làm rủi ro phân tán hơn, không làm rủi ro biến mất.

### Câu 37 — Blind execution nghĩa là gì?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao Local Executor được gọi là “blind execution engine”?

**Ví dụ như cho người 10 tuổi:** Người giao hàng chỉ cần biết giao hộp số 12 đến nhà số 8, không cần biết trong hộp là bài toán hay bánh kẹo.

**Giải thích đúng kỹ thuật:** Executor không cần biết logic chiến lược như candle pattern, RSI, LightGBM hay funding signal. Những quyết định đó phải được đóng gói sẵn thành contract: action, order type, `cancel_after_timestamp`, policy và các tham số thực thi. Cách này giữ runtime executor nhẹ, giảm leakage logic chiến lược sang phía trader machine và tránh phải mang market-data engine vào executor.

**Câu chốt khi bảo vệ:** Executor mạnh vì nó không “thông minh quá”; nó chỉ làm đúng phần việc được giao.

### Câu 38 — Executor lưu gì trong SQLite?

**Loại:** Dự kiến

**Câu hỏi:** Cơ sở dữ liệu SQLite của executor dùng để lưu những gì?

**Ví dụ như cho người 10 tuổi:** Nó giống cuốn sổ tay riêng của người giao hàng: đã nhận gói nào, đã giao đến đâu, biên nhận nào còn chưa gửi lại cho bưu điện.

**Giải thích đúng kỹ thuật:** Theo schema hiện tại, executor có các bảng như `execution_signals`, `execution_events`, `execution_acks`, `outbound_execution_events` và `recovery_state`. Chúng lần lượt giữ trạng thái signal, log sự kiện, ACK chờ gửi, event outbound chờ đồng bộ và mốc bootstrap cho recovery. Đây là local journal bền vững giúp reconnect, replay và exchange sync có nơi bám.

**Câu chốt khi bảo vệ:** SQLite không phải phụ kiện; nó là trí nhớ bền của executor.

### Câu 39 — Nếu signal đến hai lần, executor có đặt lệnh hai lần không?

**Loại:** Dự kiến

**Câu hỏi:** Nếu do retry hoặc reconnect mà signal bị gửi lặp tới local executor thì sao?

**Ví dụ như cho người 10 tuổi:** Nếu cùng một bài tập bị cô giáo phát lại lần hai, em không nên làm thành hai bài nộp riêng chỉ vì tờ giấy tới hai lần.

**Giải thích đúng kỹ thuật:** Executor có nhiều lớp dedup cục bộ: `execution_signals.signal_id` là unique, event có `event_id` unique và `(signal_id, sequence)` cũng unique. Spec còn ghi rằng signal đã ở state mở hoặc đóng sẽ bị skip khi transport gửi trùng. Vì vậy delivery có thể là at-least-once, nhưng execution cố gắng không trở thành “đặt lệnh hai lần”.

**Câu chốt khi bảo vệ:** Marcus không hứa đúng-một-lần trên dây truyền, mà dùng guard để tránh đúng-hai-lần ở nơi nguy hiểm nhất là chỗ đặt lệnh.

### Câu 40 — Nếu executor sập sau khi sàn đã nhận lệnh thì sao?

**Loại:** Bất ngờ

**Câu hỏi:** Đây là ca khó: lệnh có thể đã tới sàn, nhưng executor chết trước khi kịp ghi hết hoặc báo ngược về backend. Hệ thống xử lý thế nào?

**Ví dụ như cho người 10 tuổi:** Giống như người giao hàng đã đưa gói cho bảo vệ tòa nhà nhưng ngã xe trước khi kịp báo về văn phòng. Muốn biết gói còn ở đâu thì phải hỏi lại tòa nhà và nhìn sổ tay cũ.

**Giải thích đúng kỹ thuật:** Recovery của executor dùng SQLite bootstrap rồi chạy các pha history/replay/exchange sync. Ở pha reconciliation, nó có thể tìm lệnh theo `order_id` hoặc `clientOrderId = signal_id`, ánh xạ thành synthetic event và áp lại vào state engine. Điểm cần thừa nhận là local executor có thể khôi phục tốt hơn backend nhìn thấy ngay tức thời; visibility hệ thống-wide có thể đi sau.

**Câu chốt khi bảo vệ:** Khi crash đúng lúc xấu nhất, nguồn sự thật đầu tiên là local journal cộng với exchange sync, không phải sự may mắn.

### Câu 41 — Recovery nhiều pha hoạt động ra sao?

**Loại:** Dự kiến

**Câu hỏi:** Cụm từ “recovery nhiều pha” nghe to tát, vậy các pha chính là gì?

**Ví dụ như cho người 10 tuổi:** Muốn dọn lại lớp sau một buổi mất điện, em phải xem danh sách học sinh, lấy lại bài đã nộp, xếp lại theo thứ tự rồi mới kiểm tra xem còn thiếu gì.

**Giải thích đúng kỹ thuật:** `ExecutionRecoveryManager` đi qua các pha `BOOTSTRAP`, `PULL_HISTORY`, `REPLAY`, `EXCHANGE_SYNC`, rồi `COMPLETE`. Nó dùng `recovery_state` để nhớ đã bootstrap tới đâu, fetch history từ backend nếu có, replay event cục bộ theo sequence và cuối cùng đối chiếu trạng thái thật từ sàn. Đây là flow có cấu trúc rõ, không phải chỉ đơn giản restart process.

**Câu chốt khi bảo vệ:** Recovery của Marcus là một quy trình nhiều bước có dữ liệu bám theo, không phải nút “refresh” mơ hồ.

### Câu 42 — Reconnect WebSocket làm việc thế nào?

**Loại:** Dự kiến

**Câu hỏi:** Khi WebSocket rớt, executor tự nối lại theo cách nào?

**Ví dụ như cho người 10 tuổi:** Nếu cuộc gọi bị mất, em không bấm gọi lại ngay liên tục 100 lần. Em thử lại có khoảng nghỉ, kiểm tra bên kia còn nghe không rồi mới nói tiếp.

**Giải thích đúng kỹ thuật:** `ResilientWebSocketClient` có heartbeat interval, heartbeat timeout, stale detection, handshake ACK validation và exponential backoff reconnect. Sau khi connect lại, nó gửi handshake mới, chờ ACK hợp lệ rồi gọi `on_resync("startup" | "reconnect")`. Ở code hiện tại, local side đã gửi `replay-request` và backend đã có handler trả `replay-response` từ `ExecutionEventPort`. Tuy vậy, không nên thổi phồng lên thành bảo đảm zero-loss production-grade, vì độ mạnh của recovery còn phụ thuộc event đã được backend lưu đến đâu, timeout, và các nhánh reconciliation sau reconnect.

**Câu chốt khi bảo vệ:** Reconnect của Marcus là thực thi thật ở mức loop, heartbeat và backoff, nhưng không nên thổi phồng thành “khôi phục mọi thứ tự động”.

### Câu 43 — Reconciliation với sàn là gì?

**Loại:** Bất ngờ

**Câu hỏi:** “Order reconciliation” khác gì với việc chỉ đọc lại local state?

**Ví dụ như cho người 10 tuổi:** Nhìn sổ tay của mình chưa chắc biết hộp quà đã tới nhà người nhận hay chưa. Muốn chắc hơn phải gọi sang nhà đó hỏi lại.

**Giải thích đúng kỹ thuật:** Reconciliation là bước dùng trạng thái từ exchange để đối chiếu với local executor state, rồi ánh xạ kết quả thành synthetic execution events. Nó giúp sửa khoảng mù khi local process bị crash hoặc mạng đứt giữa đường. Nhưng đây là năng lực recovery phía local executor; không được ngụ ý rằng backend đã tự động nhận đủ mọi update đó theo cùng live path.

**Câu chốt khi bảo vệ:** Reconciliation là hỏi lại “sự thật ở sàn”, không chỉ đọc lại “điều mình nhớ”.

## Nhóm 6. Dữ liệu, học máy, backtest, leakage và validation

### Câu 44 — Pipeline dữ liệu và feature để làm gì?

**Loại:** Dự kiến

**Câu hỏi:** Tại sao đồ án không dừng ở raw price mà còn có feature pipeline?

**Ví dụ như cho người 10 tuổi:** Nhìn từng con số nhiệt độ rời rạc khó đoán thời tiết. Nhưng nếu em tính thêm nóng dần hay lạnh dần, em có manh mối rõ hơn.

**Giải thích đúng kỹ thuật:** Feature pipeline biến dữ liệu thô như OHLCV, funding hoặc spread thành đầu vào có cấu trúc cho rule hoặc ML layer. Trong repo có `funding_pipeline.py`, feature engineering và model bundle lưu kèm metadata. Dù dùng rule hay ML, việc chuẩn hóa feature vẫn giúp chiến lược có ngữ cảnh tốt hơn là chỉ nhìn từng điểm dữ liệu rời.

**Câu chốt khi bảo vệ:** Feature pipeline là cách biến dữ liệu thị trường thành tín hiệu có thể quyết định, không phải lớp trang điểm cho mô hình.

### Câu 45 — Nếu bỏ ML thì hệ thống còn giá trị không?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu hội đồng bảo “bỏ LightGBM đi thì còn gì là đồ án?”, nên trả lời thế nào?

**Ví dụ như cho người 10 tuổi:** Một bưu điện vẫn là bưu điện dù hôm nay em gửi thư viết tay thay vì thư có hình đẹp. Hình đẹp có thể giúp chọn thư quan trọng hơn, nhưng không tạo ra cả hệ thống giao thư.

**Giải thích đúng kỹ thuật:** Có. Marcus vẫn giữ giá trị cốt lõi ở signal contract, non-custodial execution boundary, persist-first backend và recovery-first executor. ML chỉ là lớp tạo hoặc lọc tín hiệu phía chiến lược. Nếu bỏ ML, nền tảng phân phối và thực thi tín hiệu vẫn hoạt động. Điều mất đi là chất lượng chiến lược, không phải kiến trúc hệ thống.

**Câu chốt khi bảo vệ:** ML là lớp chiến lược có thể thay đổi; trust boundary và execution pipeline mới là lõi kiến trúc của đồ án.

### Câu 46 — Leakage hay look-ahead là gì?

**Loại:** Dự kiến

**Câu hỏi:** Trong ngữ cảnh đồ án này, “data leakage” hoặc “look-ahead bias” nghĩa là gì?

**Ví dụ như cho người 10 tuổi:** Nó giống như em làm đề thi hôm nay nhưng lén nhìn đáp án của ngày mai. Điểm sẽ đẹp giả tạo, nhưng ra thi thật thì không còn lợi thế đó.

**Giải thích đúng kỹ thuật:** Leakage xảy ra khi feature, label hoặc quy trình backtest vô tình nhìn thấy thông tin tương lai so với thời điểm ra quyết định. Ví dụ timestamp lệch, series không căn đúng hoặc dùng dữ liệu chỉ có sau khi lệnh đáng lẽ đã được tạo. Khi đó backtest “thắng” vì được biết trước tương lai, không phải vì chiến lược giỏi.

**Câu chốt khi bảo vệ:** Leakage không làm mô hình thông minh hơn; nó chỉ làm kết quả đẹp giả.

### Câu 47 — Marcus chặn leakage bằng cách nào?

**Loại:** Dự kiến

**Câu hỏi:** Vậy trong repo hiện có những kỷ luật nào để giảm look-ahead và dữ liệu lệch thời gian?

**Ví dụ như cho người 10 tuổi:** Giống như giáo viên bắt em nộp bài theo từng mốc giờ rõ ràng, không cho đổi bài sau khi đã thấy đáp án.

**Giải thích đúng kỹ thuật:** Tài liệu thesis và planning nhấn mạnh time-based validation, signal shift trước khi tính PnL và không trộn IS/OOS/forward validation vào một biểu đồ. Phía SDK, README còn ghi composite timestamps phải aligned để tránh look-ahead bias, và `SignalTranslator` abort khi phát hiện data gap để tránh “ghost signals” dựa trên dữ liệu stale. `funding_pipeline.py` dùng `TimeSeriesSplit` cho huấn luyện theo chuỗi thời gian.

**Câu chốt khi bảo vệ:** Marcus chống leakage bằng kỷ luật dữ liệu và validation, không bằng lời hứa “mô hình em tự khắc biết”.

### Câu 48 — Walk-forward khác backtest ở đâu?

**Loại:** Dự kiến

**Câu hỏi:** Backtest, OOS, walk-forward và forward validation khác nhau chỗ nào?

**Ví dụ như cho người 10 tuổi:** Học bài cũ rồi làm lại đề cũ là backtest. Làm đề mới chưa từng xem mới gần với kiểm tra thật hơn.

**Giải thích đúng kỹ thuật:** Backtest thường replay dữ liệu lịch sử trên tập đã chọn. OOS và walk-forward kiểm tra trên các khoảng thời gian tương lai hơn so với phần dùng để hiệu chỉnh. Tài liệu insight còn nhắc rằng nếu chưa có live broker ledger, nên gọi artifact kiểu `auto_038_live` là walk-forward OOS hoặc forward validation, không nên gọi là lợi nhuận live thật.

**Câu chốt khi bảo vệ:** Càng đi về phía OOS và forward validation, bằng chứng càng gần thực tế hơn backtest thuần.

### Câu 49 — Vì sao backtest đẹp nhưng giao dịch thật vẫn lỗ?

**Loại:** Bất ngờ

**Câu hỏi:** Đây là câu rất hay: nếu backtest xanh đẹp, tại sao live hoặc forward vẫn có thể thua?

**Ví dụ như cho người 10 tuổi:** Đá bóng trong sân tập vắng người rất khác đá trận thật có gió, tiếng ồn và đối thủ tranh bóng.

**Giải thích đúng kỹ thuật:** Backtest có thể thiếu phí, trượt giá, latency, partial fill, regime shift hoặc bị overfit dữ liệu cũ. Ngay cả khi execution pipeline đúng, thị trường thật vẫn thay đổi và chiến lược có thể suy yếu. Vì vậy Marcus luôn phải tách “hệ thống phân phối đúng” khỏi “chiến lược có còn kiếm tiền không”. Một cái là engineering correctness, một cái là market truth.

**Câu chốt khi bảo vệ:** Backtest tốt là điều kiện cần để nghiêm túc, không phải vé bảo hiểm lợi nhuận.

### Câu 50 — Vì sao fee, slippage và regime lại quan trọng?

**Loại:** Dự kiến

**Câu hỏi:** Ba thứ nghe phụ là phí, trượt giá và regime có thể làm hỏng kết quả đến mức nào?

**Ví dụ như cho người 10 tuổi:** Mỗi lần mua kem mất thêm ít tiền đi xe và hàng hôm nay đông hơn hôm qua, lợi nhuận “trên giấy” sẽ khác hẳn tiền còn lại thật trong túi.

**Giải thích đúng kỹ thuật:** CLI backtest trong SDK có tham số maker fee, taker fee và slippage vì chỉ cần bỏ qua vài giả định nhỏ này, chiến lược lợi nhuận mỏng có thể chuyển thành lỗ. Regime change còn nguy hiểm hơn: mô hình học từ giai đoạn A có thể suy yếu mạnh ở giai đoạn B. Đó là lý do phải nhìn validation ladder thay vì chỉ nhìn một equity curve đẹp.

**Câu chốt khi bảo vệ:** Engineering tốt không cứu được một backtest đã quá lạc quan về thị trường thật.

### Câu 51 — Mức bằng chứng của ML hiện tại là gì?

**Loại:** Dự kiến

**Câu hỏi:** Nên mô tả lớp ML/LightGBM trong đồ án ở mức nào để vừa đúng vừa không tự làm yếu mình?

**Ví dụ như cho người 10 tuổi:** Em có thể nói “em đã làm được robot chấm điểm thử” thay vì nói “robot của em chắc chắn chấm tốt hơn mọi giáo viên”.

**Giải thích đúng kỹ thuật:** Repo có bằng chứng rằng pipeline feature/model tồn tại: `funding_pipeline.py`, `TimeSeriesSplit`, model bundle và một số ví dụ feature engineering. Nhưng tài liệu insight nhắc rất rõ rằng claim “ML cải thiện kết quả” chỉ mạnh khi có bảng số so với baseline, fee/slippage, Sharpe, drawdown và OOS/forward validation tương ứng. Vì vậy nên gọi đây là lớp thực nghiệm hoặc lớp tăng cường chiến lược, trừ khi đã mang đủ số liệu.

**Câu chốt khi bảo vệ:** Với ML, điều làm câu trả lời mạnh không phải tên mô hình mà là mức bằng chứng đi kèm.

## Nhóm 7. Giới hạn, phương án thay thế, failure mode và câu hỏi bất ngờ

### Câu 52 — Không giữ key ở backend có chắc an toàn tuyệt đối không?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu backend không giữ key, có thể kết luận hệ thống “an toàn tuyệt đối” không?

**Ví dụ như cho người 10 tuổi:** Không để ví ở lớp học giúp đỡ lo mất ví tập thể, nhưng em vẫn có thể làm rơi ví ở nhà hay ngoài đường.

**Giải thích đúng kỹ thuật:** Không. Marcus chỉ thay đổi risk boundary: nó giảm rủi ro tập trung vì platform không gom exchange credential của trader. Nhưng máy local vẫn có thể bị malware, secret bot vẫn phải được bảo vệ, và `wsToken` hay runtime transport vẫn có rủi ro vận hành riêng. Vì vậy câu trung thực là “an toàn hơn về custody model”, không phải “an toàn tuyệt đối”.

**Câu chốt khi bảo vệ:** Điểm mạnh của Marcus là phân tán rủi ro nhạy cảm, không phải hứa hẹn xóa sạch rủi ro.

### Câu 53 — Nếu creator cố tình gửi signal xấu thì trader được bảo vệ thế nào?

**Loại:** Dự kiến

**Câu hỏi:** Hệ thống có cơ chế nào bảo vệ trader trước trường hợp creator có động cơ xấu?

**Ví dụ như cho người 10 tuổi:** Trường học có thể kiểm tra người nộp bài là ai và lưu lịch sử, nhưng không thể cam kết mọi bài nộp đều là ý tưởng hay.

**Giải thích đúng kỹ thuật:** Marcus bảo vệ ở mức hệ thống bằng identity bot, HMAC, subscription scope, backtest evidence, audit trail và khả năng trader chạy dry-run hoặc đặt giới hạn thực thi cục bộ. Tuy vậy, nếu creator gửi tín hiệu hợp lệ nhưng có ý đồ xấu về mặt kinh tế, hệ thống không tự chứng minh được đó là “tín hiệu tốt”. Quyền chọn bot và đánh giá evidence vẫn nằm ở trader.

**Câu chốt khi bảo vệ:** Marcus nâng khả năng kiểm chứng và truy vết, chứ không biến creator thành người đáng tin tuyệt đối.

### Câu 54 — Vì sao không cho backend đặt lệnh luôn?

**Loại:** Dự kiến

**Câu hỏi:** Nếu mục tiêu là nhanh và tiện, tại sao không để backend cầm API key và đặt lệnh trực tiếp?

**Ví dụ như cho người 10 tuổi:** Đúng là nhờ một người đứng giữa cầm hết chìa khóa sẽ tiện hơn, nhưng lúc người đó sai hoặc bị trộm thì mọi nhà cùng gặp rắc rối.

**Giải thích đúng kỹ thuật:** Để backend đặt lệnh trực tiếp sẽ đơn giản hóa vận hành nhưng làm sụp trust boundary cốt lõi của Marcus. Khi đó platform trở thành điểm custody tập trung, phải gánh bảo mật khóa giao dịch của nhiều trader và thay đổi hoàn toàn nature của đồ án. Marcus cố ý chấp nhận phức tạp runtime ở local executor để giữ quyền thực thi ở máy người dùng.

**Câu chốt khi bảo vệ:** Không cho backend đặt lệnh luôn là một lựa chọn có chủ đích về mô hình rủi ro, không phải do thiếu năng lực kỹ thuật.

### Câu 55 — Nếu mạng đứt đúng lúc đặt lệnh thì ai biết kết quả?

**Loại:** Dự kiến

**Câu hỏi:** Khi local executor gửi lệnh đi rồi mạng đứt, làm sao biết lệnh có khớp hay chưa?

**Ví dụ như cho người 10 tuổi:** Em gọi taxi rồi điện thoại hết pin ngay sau đó. Muốn biết taxi có đến không thì phải kiểm tra lại từ ứng dụng hoặc hỏi tổng đài, không thể chỉ đoán.

**Giải thích đúng kỹ thuật:** Local journal ghi lại signal, order state và sequence cục bộ trước hoặc trong các bước thực thi có thể. Sau đó recovery/reconciliation có thể hỏi lại exchange bằng `order_id` hoặc `clientOrderId = signal_id` để ánh xạ kết quả thật thành event. Backend có thể chưa biết ngay ở thời điểm mạng đứt, nhưng local executor và exchange vẫn còn manh mối để khôi phục sự thật sau đó.

**Câu chốt khi bảo vệ:** Khi mạng đứt, câu trả lời đúng là “hỏi lại nguồn thật”, không phải “tin vào trạng thái cuối cùng vừa nhìn thấy”.

### Câu 56 — Nếu WebSocket ngắt lâu thì có mất signal không?

**Loại:** Bất ngờ

**Câu hỏi:** Executor mất kết nối WebSocket một lúc dài thì có thể bỏ lỡ signal không?

**Ví dụ như cho người 10 tuổi:** Nếu em rời điện thoại khỏi tai quá lâu, vài câu trong cuộc gọi có thể đã trôi qua. Gọi lại giúp nối tiếp, nhưng không tự động đảm bảo nghe lại toàn bộ nếu không có ghi âm hay sổ chép.

**Giải thích đúng kỹ thuật:** Câu trung thực là vẫn có thể bỏ lỡ delivery live ở một số cửa sổ lỗi. Reconnect core với handshake, heartbeat và backoff là có thật; local executor còn có nhánh `replay-request -> replay-response` qua WebSocket và backend đã có handler phục vụ từ `execution_event`. Tuy vậy, điều đó chưa đủ để hứa “không mất gì cả” trong mọi điều kiện, vì còn phụ thuộc event đã được persist đến đâu, timeout, exchange reconciliation và các failure mode rộng hơn. Marcus giảm hậu quả bằng SQLite local journal, replay theo sequence và recovery/history path, chứ không nên tự nhận zero-loss tuyệt đối.

**Câu chốt khi bảo vệ:** WebSocket reconnect có thật, còn zero-loss live delivery thì chưa nên tự nhận khi recovery path còn một phần dang dở.

### Câu 57 — Marcus có exactly-once không?

**Loại:** Dự kiến

**Câu hỏi:** Nếu hội đồng hỏi thẳng “hệ thống có đảm bảo exactly-once delivery không?”, nên trả lời thế nào?

**Ví dụ như cho người 10 tuổi:** Xe thư có thể lỡ giao lại cùng một lá thư hai lần, nên em phải có người gác cổng biết “lá này em đã nhận rồi”.

**Giải thích đúng kỹ thuật:** Theo đặc tả 12, Marcus nên được mô tả là `at-least-once plus dedup guards`, không phải exactly-once toàn hệ thống. Có nhiều lớp chặn duplicate ở Redis, DB, local executor và backend execution-event sync, nhưng transport qua Kafka/WebSocket và reconnect/retry khiến việc nói exactly-once là quá mạnh. Nói đúng semantics làm phần reliability thuyết phục hơn.

**Câu chốt khi bảo vệ:** Marcus chống hậu quả của delivery lặp, chứ không nên được quảng bá là loại bỏ hoàn toàn delivery lặp.

### Câu 58 — Nếu cần nhiều pod hoặc nhiều executor hơn thì điểm nghẽn là gì?

**Loại:** Bất ngờ

**Câu hỏi:** Nếu ngày mai muốn mở rộng lên rất nhiều executor, phần nào của kiến trúc hiện tại đáng lo nhất?

**Ví dụ như cho người 10 tuổi:** Khi lớp có 10 bạn, cô giáo nhớ ai ngồi đâu bằng đầu được. Khi lớp có 1.000 bạn, phải có sơ đồ chỗ ngồi và cách phát giấy tốt hơn.

**Giải thích đúng kỹ thuật:** Những điểm đáng lo hiện nay là session registry còn in-memory theo pod, fanout WebSocket có đoạn blocking, phân phối tải phụ thuộc routing/Kafka key, và benchmark scale chưa được chứng minh đầy đủ. Tài liệu backend còn tự nêu hướng đi sang distributed session registry. Vì vậy câu đúng là đã thấy trước nút thắt, nhưng chưa nên nói đã giải xong bài toán scale-out.

**Câu chốt khi bảo vệ:** Em biết bottleneck ở đâu là điểm cộng; chỉ có điều em không được giả vờ rằng bottleneck đó đã biến mất.

### Câu 59 — Điều gì là design goal, điều gì đã có bằng chứng?

**Loại:** Dự kiến

**Câu hỏi:** Nếu phải phân ranh giữa “đã làm được” và “đang hướng tới”, em sẽ nói sao?

**Ví dụ như cho người 10 tuổi:** Có thứ giống như bài toán em đã giải xong trên bảng; có thứ mới là ý tưởng cho bài nâng cao em chưa làm đến cuối.

**Giải thích đúng kỹ thuật:** Đã có evidence mạnh cho HMAC ingress, persist-first signal capture, multiple dedup guards, backtest upload, Local Executor giữ key local, SQLite journal, reconnect core, replay theo sequence, audit-push balance sync và recovery nhiều pha. Còn các phần nên giữ là design goal hoặc chưa nên overclaim gồm scale-out session registry đa pod, benchmark production-grade đầy đủ, và mọi claim lớn về hàng nghìn executor hay zero-loss trong mọi sự cố mạng/sàn. Chia ranh như vậy giúp bảo vệ vững hơn.

**Câu chốt khi bảo vệ:** Sức mạnh của câu trả lời là biết chính xác cái gì đã chứng minh và cái gì mới là mục tiêu thiết kế.

### Câu 60 — Nếu phải lược bớt hệ thống, nên giữ lại thứ gì cuối cùng?

**Loại:** Dự kiến

**Câu hỏi:** Nếu bị ép đơn giản hóa hệ thống, nên bỏ gì trước và giữ gì đến cuối?

**Ví dụ như cho người 10 tuổi:** Khi dọn vali, em có thể bỏ bớt đồ trang trí trước, nhưng không thể bỏ bàn chải và ví tiền trước rồi mới giữ lại bìa màu.

**Giải thích đúng kỹ thuật:** Nếu cần rút gọn, nên bỏ những phần optional trước như một số đường demo mở rộng hoặc lớp decouple chưa cần cho bối cảnh nhỏ. Thứ nên giữ cuối cùng là trust boundary cốt lõi: signal contract, persist-first backend, Local Executor giữ key local và local recovery journal. Nếu bỏ các phần này, Marcus sẽ không còn là Marcus mà biến thành một dạng copy-trading tập trung giản lược.

**Câu chốt khi bảo vệ:** Muốn đơn giản hóa thì bỏ phần trang trí trước, không bỏ phần định nghĩa bản sắc kiến trúc của hệ thống.

## Phụ lục kỹ thuật sâu — ERD và persistence (không tính vào 60 câu chính)

Phần này dùng khi hội đồng đi sâu vào schema, thực thể và ranh giới giữa quan hệ logic với quan hệ có ràng buộc thật trong code.

### ERD 01 — Core backend nên vẽ những bảng nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu chỉ có một slide ERD cho backend Marcus thì những bảng nào bắt buộc phải có mặt?

**Ví dụ như cho người 10 tuổi:** Nếu vẽ sơ đồ một trường học, em phải có lớp học, học sinh, giáo viên và sổ điểm chính. Không cần mang luôn cả kho chổi lau nhà vào sơ đồ đầu tiên.

**Giải thích đúng kỹ thuật:** Theo `20-domain-model-erd.md`, core backend nên xoay quanh `users`, `bots`, `exchanges`, `signals`, `subscriptions`, `raw_events` và `bot_backtest_runs`. Nếu cần rút gọn hơn nữa thì có thể đẩy `raw_events` thành một callout bên cạnh, nhưng không nên bỏ `subscriptions` vì ở đó có `ws_token` và `executor_connected`, tức là vừa liên quan business vừa liên quan runtime.

**Câu chốt khi bảo vệ:** ERD backend đúng không phải ERD nhiều bảng nhất, mà là ERD giữ đúng các bảng đang mang nghĩa nghiệp vụ và routing.

### ERD 02 — Vì sao ERD backend dùng business key nhiều hơn FK?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao ERD của Marcus không phải kiểu ORM graph đầy đủ với FK nối dày đặc giữa mọi bảng?

**Ví dụ như cho người 10 tuổi:** Thay vì bắt mọi tờ giấy phải dán vào nhau bằng ghim sắt, có lúc người ta chỉ ghi cùng mã số lên nhiều tờ rồi đối chiếu bằng mã đó.

**Giải thích đúng kỹ thuật:** Spec 20 nói rõ core persistence của backend liên kết chủ yếu bằng string business key như `user_id`, `bot_id`, `signal_id`, `run_id`, hơn là FK chặt giữa mọi bảng. Cách này gần với contract và ID nghiệp vụ đi qua API hơn, nhưng khi vẽ ERD phải rất trung thực: đâu là FK thật, đâu chỉ là link logic. Nếu vẽ mọi liên kết như FK/JPA relation thì sơ đồ sẽ “đẹp hơn code” và sai hiện trạng.

**Câu chốt khi bảo vệ:** Marcus hiện ưu tiên business identity xuyên lớp hơn là ép toàn bộ mô hình thành một graph FK chặt.

### ERD 03 — `users`, `bots`, `exchanges` nối nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong cụm bảng nền tảng nhất, đâu là quan hệ thật và đâu là quan hệ logic?

**Ví dụ như cho người 10 tuổi:** Có một mối quan hệ giống như học sinh thuộc đúng một lớp có sổ điểm chính thức; còn có mối quan hệ chỉ là ghi tên giáo viên phụ trách bằng mã số trên giấy.

**Giải thích đúng kỹ thuật:** `bots.exchange_id` là FK thật tới `exchanges.id`; ở entity còn thấy `@ManyToOne` và `@JoinColumn(name = "exchange_id")`. Ngược lại, `bots.developer_id` chỉ là liên kết logic tới `users.user_id`, không phải FK chặt được xác minh trong spec 20. Khi bảo vệ ERD nên nói thẳng: phần “bot thuộc exchange” được ràng buộc thật hơn phần “bot thuộc developer”.

**Câu chốt khi bảo vệ:** Trong core backend, `exchange` là quan hệ FK rõ nhất, còn `developer` đang đi theo business key logic.

### ERD 04 — `signals` nối với `bots` theo cách nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao `signals.bot_id` không nên được vẽ như FK thẳng sang `bots.id` nếu bám đúng code hiện tại?

**Ví dụ như cho người 10 tuổi:** Hai quyển sổ cùng ghi “đội bóng số 7” thì em biết chúng liên quan, nhưng không có nghĩa là hai quyển sổ đó được đóng chung bằng một cái khóa thật.

**Giải thích đúng kỹ thuật:** `SignalEntity` có trường `signalId`, `botId`, `marketType`, `orderType`, `status`, `metadata`, `policies`, nhưng spec 20 nhấn mạnh `signals.bot_id` là logical link tới `bots.bot_id`, không phải FK/JPA relation đã được xác minh tới `bots.id`. Điều này rất quan trọng khi hội đồng hỏi “ERD của em là ERD vật lý hay ERD logic”. Với Marcus, phần này là logic link bám business key.

**Câu chốt khi bảo vệ:** `signals` biết bot nào phát ra tín hiệu, nhưng hiện biết qua business key hơn là qua FK cứng trong persistence.

### ERD 05 — Vì sao `subscriptions` vừa là join table vừa là security table?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Bảng `subscriptions` trong Marcus có gì đặc biệt mà không thể xem như join table đơn giản?

**Ví dụ như cho người 10 tuổi:** Nó không chỉ là danh sách “bạn nào học lớp nào”, mà còn giữ cả vé vào cửa và trạng thái bạn đó đã có mặt trong lớp hay chưa.

**Giải thích đúng kỹ thuật:** `subscriptions` nối logic giữa `users.user_id` và `bots.bot_id`, nhưng đồng thời còn giữ `user_subscription_id`, `ws_token`, `status` và `executor_connected`. `UserSubscriptionEntity` cùng mapper cho thấy `wsToken` và `executorConnected` là data thật, không phải field tưởng tượng. Vì vậy nếu ERD bỏ `subscriptions` hoặc coi nó là cầu nối mỏng không có nghiệp vụ thì sẽ bỏ lỡ phần security/routing rất quan trọng của Local Executor path.

**Câu chốt khi bảo vệ:** `subscriptions` là bảng giao giữa business relation và executor routing, nên nó nặng nghĩa hơn một join table thông thường.

### ERD 06 — `raw_events` khác `signals` ở đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao backend vừa có `signals` vừa có `raw_events`, hai bảng này không trùng vai trò sao?

**Ví dụ như cho người 10 tuổi:** Một quyển sổ ghi “quyết định cuối cùng của giáo viên”, còn quyển kia ghi cả tin nhắn, phiếu nháp và lịch sử trao đổi trong ngày. Cùng liên quan đến lớp học, nhưng không phải cùng một việc.

**Giải thích đúng kỹ thuật:** `signals` là thực thể nghiệp vụ đã đi qua validate và mang ý nghĩa giao dịch rõ ràng. `raw_events` là log append-only cho audit/replay, giữ `event_id`, `idempotency_key`, `correlation_id`, `type`, `payload`, `source_conn_id`, `sequence_no`. Vì vậy `raw_events` không thay `signals`, và `signals` cũng không thay `raw_events`. Một bảng là business state, một bảng là event evidence.

**Câu chốt khi bảo vệ:** `signals` trả lời “quyết định nào tồn tại”, còn `raw_events` trả lời “mọi dấu vết giao tiếp đi qua hệ thống là gì”.

### ERD 07 — Vì sao không nên đưa `ExecutionEvent` vào core backend ERD?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hệ thống có execution event thật, sao spec 20 lại cảnh báo không nên vẽ nó như entity cốt lõi trong ERD backend?

**Ví dụ như cho người 10 tuổi:** Khi vẽ sơ đồ trường học, em không bắt đầu bằng camera hành lang hay loa phát thanh, dù chúng có thật. Em bắt đầu bằng lớp, học sinh và giáo viên trước.

**Giải thích đúng kỹ thuật:** `20-domain-model-erd.md` nói rõ nếu đang biểu diễn cụm JPA core của backend thì không nên kéo `ExecutionEvent` vào như hero entity. Nếu muốn nói đến audit/event persistence ở cấp này thì dùng `raw_events`. Lý do là execution lifecycle có cụm riêng và còn gắn với executor/runtime semantics; trộn nó vào ERD core sẽ làm người xem tưởng đó là trung tâm của persistence model.

**Câu chốt khi bảo vệ:** Đưa đúng entity vào đúng sơ đồ cũng quan trọng như vẽ đúng quan hệ giữa chúng.

### ERD 08 — `bot_backtest_runs` và hai bảng history nên hiểu thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong phần backtest persistence, bảng `bot_backtest_runs` đóng vai trò gì so với `bot_historical_portfolios` và `bot_historical_closed_trades`?

**Ví dụ như cho người 10 tuổi:** Hãy nghĩ `bot_backtest_runs` là bìa hồ sơ, còn hai bảng còn lại là các trang chi tiết điểm số và các lần làm bài bên trong hồ sơ đó.

**Giải thích đúng kỹ thuật:** `V12__bot_backtest_results.sql` tạo `bot_backtest_runs` với `run_id` làm hạt nhân nhận diện một lần chạy. Hai bảng history mang `run_id` để gắn chuỗi equity và closed trades vào đúng run. Điều quan trọng là migration hiện nhấn mạnh grouping bằng `run_id`, chứ không cho thấy một mạng FK dày đặc. Khi trả lời, nên nói đây là mô hình “run header + analytical children”, không phải một entity backtest đơn lẻ.

**Câu chốt khi bảo vệ:** Backtest persistence của Marcus đi theo mô hình một bản chạy cha và nhiều bảng lịch sử con theo `run_id`.

### ERD 09 — V20 nói gì về business rule của subscription?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Migration `V20__fix_subscription_active_uniqueness.sql` cho thấy điều gì về luật nghiệp vụ thật của hệ thống?

**Ví dụ như cho người 10 tuổi:** Nó giống như sửa lại nội quy để nói rõ rằng một học sinh chỉ được có một ghế đang dùng trong cùng một lớp, thay vì có nhiều vé “đang hoạt động” cùng lúc.

**Giải thích đúng kỹ thuật:** Ban đầu `subscriptions` có uniqueness theo `(user_id, bot_id, status)`. V20 đổi sang unique active subscription theo `(user_id, bot_id)` với điều kiện `status = 'ACTIVE'`. Điều này cho thấy luật nghiệp vụ thật không phải “mọi status đều duy nhất”, mà là “không được có hai subscription ACTIVE cho cùng user-bot”. Đây là ví dụ rất tốt để bảo vệ rằng schema đang phản ánh business invariant cụ thể.

**Câu chốt khi bảo vệ:** Migration tốt nhất không chỉ đổi cột; nó tiết lộ luật nghiệp vụ mà hệ thống thật sự đang muốn bảo vệ.

### ERD 10 — Vì sao `execution_signals` là hero table của SQLite executor?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu phải vẽ một ERD cho SQLite của Local Executor, tại sao `execution_signals` nên là bảng trung tâm?

**Ví dụ như cho người 10 tuổi:** Đây giống như bìa hồ sơ chính của từng bài tập. Mọi ghi chú, biên nhận và trạng thái khôi phục đều quay quanh bìa hồ sơ đó.

**Giải thích đúng kỹ thuật:** Spec 21 nói rõ SQLite runtime hiện xoay quanh `execution_signals`, rồi `execution_events`, `execution_acks` và `recovery_state` bám vào nó. `execution_signals` giữ `signal_id` unique cùng trạng thái signal/order/position mới nhất, nên nó là snapshot table trung tâm. Các bảng còn lại chủ yếu ghi log, outbox hoặc metadata phục hồi, chứ không thay thế snapshot này.

**Câu chốt khi bảo vệ:** Với SQLite executor, nếu backend ERD xoay quanh business entities thì local ERD xoay quanh một signal-state hero table.

### ERD 11 — `execution_events`, `execution_acks` và `outbound_execution_events` khác nhau ra sao?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Ba bảng nghe khá giống nhau này khác vai trò ở đâu?

**Ví dụ như cho người 10 tuổi:** Một quyển là nhật ký mọi việc đã xảy ra, một hộp là biên nhận còn chờ gửi đi, và một hộp khác là thư outbound còn xếp hàng để chuyển.

**Giải thích đúng kỹ thuật:** `execution_events` là append-only log của sự kiện thực thi đã được chấp nhận, có `event_id` unique và `UNIQUE(signal_id, sequence)`. `execution_acks` là hàng đợi ACK cục bộ chờ giao về backend. `outbound_execution_events` là hàng đợi cho event outbound cần đồng bộ. Nếu trộn ba bảng này khi vẽ ERD, hội đồng sẽ khó thấy được ranh giới giữa log lịch sử và queue cần giao tiếp mạng.

**Câu chốt khi bảo vệ:** Trong SQLite của executor, “đã xảy ra”, “cần xác nhận” và “cần gửi đi” là ba loại dữ liệu khác nhau.

### ERD 12 — `recovery_state` là business data hay technical metadata?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Bảng `recovery_state` nên được giải thích như dữ liệu nghiệp vụ hay dữ liệu kỹ thuật?

**Ví dụ như cho người 10 tuổi:** Nó giống như miếng giấy đánh dấu “đọc đến trang nào rồi” trong truyện, chứ không phải nội dung chính của cuốn truyện.

**Giải thích đúng kỹ thuật:** `recovery_state` lưu mốc như `bootstrap_sequence` để recovery manager biết đã bootstrap tới đâu cho từng `signal_id`. Nó không đại diện cho ý nghĩa giao dịch trực tiếp như lệnh mua hay vị thế, mà là metadata phục vụ quy trình khôi phục. Vì vậy trên ERD nên vẽ nó gần cụm recovery/control plane, không nên đặt ngang hàng với bảng business state chính nếu không có chú thích.

**Câu chốt khi bảo vệ:** `recovery_state` không nói “đã trade gì”, nó nói “đã khôi phục đến đâu”.

### ERD 13 — Vì sao không được overclaim FK enforcement trong SQLite?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `local_store.py` khai báo FOREIGN KEY, có nên nói SQLite của executor đã enforce chặt mọi quan hệ như PostgreSQL không?

**Ví dụ như cho người 10 tuổi:** Vẽ cửa khóa trên bản thiết kế không có nghĩa là lúc sử dụng người ta luôn nhớ bấm chốt khóa.

**Giải thích đúng kỹ thuật:** Spec 21 nhắc rõ không nên overclaim FK enforcement nếu runtime file chưa chứng minh `PRAGMA foreign_keys=ON` được bật như một invariant vận hành. Nghĩa là quan hệ được khai báo trong schema là một tín hiệu tốt, nhưng mức enforcement thực tế phải nói cẩn thận hơn. Khi bị hỏi kỹ, câu an toàn là “có khai báo FK và thiết kế dựa trên quan hệ đó, nhưng bằng chứng enforcement runtime phải nói đúng mức”.

**Câu chốt khi bảo vệ:** Với SQLite, khai báo quan hệ chưa tự động đồng nghĩa với bằng chứng enforcement mạnh như ở một RDBMS server-side chuẩn.

### ERD 14 — `wsToken` đã persist thì vì sao session registry vẫn là in-memory?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nghe có vẻ mâu thuẫn: `ws_token` được lưu ở `subscriptions`, vậy tại sao backend vẫn nói session registry hiện là in-memory?

**Ví dụ như cho người 10 tuổi:** Danh sách học sinh của lớp có thể được lưu trong sổ trường, nhưng việc “hôm nay em nào đang thực sự ngồi trong lớp nào” vẫn có thể do giáo viên tự ghi tạm trên bảng.

**Giải thích đúng kỹ thuật:** `ws_token` persist trong `subscriptions` là credential/routing identity gắn với quan hệ trader-bot. Nhưng `ExecutorSessionRegistry` đang giữ `WebSocketSession` runtime trong memory của từng pod, tức là presence/connection state sống theo process. Hai việc này khác nhau: một cái là identity bền, một cái là handle kết nối đang mở. Hiểu sai điểm này sẽ làm ERD và sơ đồ runtime chồng lấn lên nhau.

**Câu chốt khi bảo vệ:** Persisted token là dữ liệu định danh, còn session registry in-memory là dữ liệu hiện diện của kết nối sống.

### Sơ đồ ERD 01 — Core backend đọc theo “FK thật + link logic”

Lưu ý khi nói trên slide: sơ đồ dưới đây gom cả quan hệ FK thật và quan hệ logic theo business key vào cùng một ERD để người nghe thấy tổng thể. Khi thuyết trình phải nói rõ: trong cụm này, `bots.exchange_id -> exchanges.id` là FK thật đã được xác minh; nhiều cạnh còn lại là quan hệ logic theo `user_id`, `bot_id`, `run_id`, `user_subscription_id`.

```mermaid
erDiagram
    USERS {
        string id PK
        string user_id UK
        string username UK
        string email UK
        string role
        boolean is_banned
    }

    EXCHANGES {
        string id PK
        string exchange_id UK
        string name
        boolean is_active
    }

    BOTS {
        string id PK
        string bot_id UK
        string developer_id
        string exchange_id FK
        string api_key
        string secret_key
        string status
    }

    SIGNALS {
        string id PK
        string signal_id UK
        string bot_id
        string symbol
        string action
        string market_type
        string order_type
        string status
    }

    SUBSCRIPTIONS {
        string id PK
        string user_subscription_id UK
        string user_id
        string bot_id
        string ws_token
        string status
        boolean executor_connected
    }

    RAW_EVENTS {
        string id PK
        string event_id
        string bot_id
        string user_subscription_id
        string idempotency_key
        string correlation_id
        string source_conn_id
        long sequence_no
    }

    BOT_BACKTEST_RUNS {
        string run_id PK
        string bot_id
        string run_name
        string metrics_json
    }

    BOT_HISTORICAL_PORTFOLIOS {
        string id PK
        string run_id
        string bot_id
        datetime timestamp
        decimal equity
        string data_source
    }

    BOT_HISTORICAL_CLOSED_TRADES {
        string id PK
        string run_id
        string bot_id
        string trade_id
        string symbol
        decimal pnl
        datetime exit_timestamp
    }

    EXCHANGES ||--o{ BOTS : "FK exchange_id -> id"
    USERS ||--o{ BOTS : "logical user_id -> developer_id"
    BOTS ||--o{ SIGNALS : "logical bot_id -> bot_id"
    USERS ||--o{ SUBSCRIPTIONS : "logical user_id -> user_id"
    BOTS ||--o{ SUBSCRIPTIONS : "logical bot_id -> bot_id"
    BOTS ||--o{ RAW_EVENTS : "logical bot_id -> bot_id"
    SUBSCRIPTIONS ||--o{ RAW_EVENTS : "logical user_subscription_id"
    BOTS ||--o{ BOT_BACKTEST_RUNS : "logical bot_id"
    BOT_BACKTEST_RUNS ||--o{ BOT_HISTORICAL_PORTFOLIOS : "logical run_id"
    BOT_BACKTEST_RUNS ||--o{ BOT_HISTORICAL_CLOSED_TRADES : "logical run_id"
```

### Sơ đồ ERD 02 — SQLite executor đọc theo “snapshot + append-only + outbox”

Lưu ý khi nói trên slide: sơ đồ này là ERD cục bộ của Local Executor, không phải ERD backend. `execution_signals` là hero table dạng snapshot, còn `execution_events`, `execution_acks`, `outbound_execution_events`, `recovery_state` là các bảng log/outbox/metadata xoay quanh nó.

```mermaid
erDiagram
    EXECUTION_SIGNALS {
        int id PK
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
        string order_id
        string order_symbol
        string entry_client_order_id
        string execution_phase
    }

    EXECUTION_EVENTS {
        int id PK
        string event_id UK
        string signal_id FK
        int sequence
        string event_type
        string sent_at
    }

    EXECUTION_ACKS {
        int id PK
        string event_id UK
        string signal_id FK
        string status
        int delivery_attempts
    }

    OUTBOUND_EXECUTION_EVENTS {
        int id PK
        string event_id UK
        string signal_id FK
        int sequence
        string event_type
        int delivery_attempts
    }

    RECOVERY_STATE {
        string signal_id PK
        int bootstrap_sequence
        string recovered_at
    }

    EXECUTION_SIGNALS ||--o{ EXECUTION_EVENTS : "signal_id"
    EXECUTION_SIGNALS ||--o{ EXECUTION_ACKS : "signal_id"
    EXECUTION_SIGNALS ||--o{ OUTBOUND_EXECUTION_EVENTS : "signal_id"
    EXECUTION_SIGNALS ||--|| RECOVERY_STATE : "signal_id"
```

### ERD 15 — Vì sao `signals` phải đọc theo current schema chứ không chỉ theo V1?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng mở `V1__initial_schema.sql` rồi hỏi “sao bảng `signals` của em lúc nói lại giàu hơn file này?”, nên trả lời thế nào?

**Ví dụ như cho người 10 tuổi:** Bản vẽ ngôi nhà lúc mới xin phép xây thường chưa giống hệt ngôi nhà sau khi đã xây thêm tầng, thêm cửa sổ và sửa nội thất.

**Giải thích đúng kỹ thuật:** `V1__initial_schema.sql` chỉ cho thấy phiên bản đầu của `signals`: `signal_id`, `bot_id`, `action`, `entry`, `stop_loss`, `take_profit`, `status`, `metadata`. Sau đó schema được mở rộng qua các migration như `V7__add_v2_signals_fields.sql` để thêm `market_type`, `order_type`, và `V10__add_signal_order_columns.sql` để thêm `order_id`, `order_symbol`. Entity hiện tại còn có `symbol`, `amount`, `leverage`, `margin_mode`, `reduce_only`, `timeframe`, `policies`. Vì vậy ERD phòng bảo vệ phải bám current state, không được bám snapshot cũ.

**Câu chốt khi bảo vệ:** Khi bị hỏi ERD, em phải trả lời theo schema hiện hành, không theo ảnh chụp quá khứ của migration đầu tiên.

### ERD 16 — Unique constraint nào đáng mang ra bảo vệ nhất?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu phải chọn vài unique constraint “đáng tiền nhất” để nói với hội đồng, nên chọn những cái nào?

**Ví dụ như cho người 10 tuổi:** Trong một trường học, vài nội quy quan trọng nhất là mỗi học sinh có một mã số riêng và một chỗ ngồi đang dùng không được trùng.

**Giải thích đúng kỹ thuật:** Ở backend, các unique/invariant đáng nói nhất là `users.user_id/username/email`, `bots.bot_id`, `signals.signal_id`, `raw_events(bot_id, idempotency_key)`, và unique active subscription theo `V20` trên `(user_id, bot_id)` khi `status='ACTIVE'`. Ở executor local, các unique quan trọng là `execution_signals.signal_id`, `execution_events.event_id`, `UNIQUE(signal_id, sequence)`, `execution_acks.event_id`, `outbound_execution_events.event_id`. Đây là những rào chắn thực tế chống trùng và giữ semantics vận hành.

**Câu chốt khi bảo vệ:** Một ERD tốt không chỉ có box và line; nó phải lộ ra được các uniqueness đang giữ hệ thống khỏi vỡ semantics.

### ERD 17 — Index nào cho thấy `raw_events` không phải bảng trang trí?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Làm sao chứng minh `raw_events` là bảng dùng thật cho audit/replay, không chỉ là nơi đổ JSON cho đủ?

**Ví dụ như cho người 10 tuổi:** Nếu một cuốn sổ có sẵn tab theo ngày, theo người gửi và theo số thứ tự, em biết người ta thật sự định tra cứu lại nó, chứ không chỉ cất đại.

**Giải thích đúng kỹ thuật:** `V5__raw_events_schema.sql` và `RawEventEntity` cho thấy nhiều index có mục đích rõ: `(bot_id, idempotency_key)` cho dedup, `(bot_id, sequence_no)` cho replay theo thứ tự, `correlation_id` cho trace, `source_conn_id` cho route replay-response/audit-push, `received_at` cho audit range, `processed` cho worker. `SpringDataRawEventRepository` còn có query theo `correlation_id`, `user_subscription_id` và heartbeat mới nhất. Nghĩa là bảng này đã được thiết kế như read source thật.

**Câu chốt khi bảo vệ:** `raw_events` đáng tin vì vừa có schema vừa có query path phục vụ replay, trace và heartbeat, không chỉ có ý tưởng.

### ERD 18 — `user_subscription_id` khác gì `user_id + bot_id`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `user_id` và `bot_id`, vì sao còn cần thêm `user_subscription_id`?

**Ví dụ như cho người 10 tuổi:** Một học sinh học một lớp là quan hệ đủ để biết em học đâu, nhưng mỗi lần phát thẻ thư viện cho em vẫn cần một mã thẻ riêng để giao dịch và truy dấu chính xác hơn.

**Giải thích đúng kỹ thuật:** `user_id + bot_id` mô tả quan hệ business ở mức ai theo bot nào. `user_subscription_id` là identifier riêng của một subscription record, hữu ích cho trace, mapping domain, audit và có thể chịu được evolution của business rule tốt hơn là ghép composite key ở mọi nơi. Nó cũng giúp `raw_events.user_subscription_id` và các query theo subscription cụ thể rõ nghĩa hơn.

**Câu chốt khi bảo vệ:** `user_subscription_id` là identity của bản ghi subscription, không chỉ là phép nối hai mã business.

### ERD 19 — Vì sao `bot_historical_*` không nên bị kể như FK tree hoàn chỉnh?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** `bot_backtest_runs`, `bot_historical_portfolios`, `bot_historical_closed_trades` nhìn rất giống cây cha-con. Sao vẫn phải nói cẩn thận?

**Ví dụ như cho người 10 tuổi:** Một tập hồ sơ có bìa và nhiều trang bên trong, nhưng nếu chưa thấy ghim đóng thật trong tay thì em không nên khẳng định mọi trang đều bị ràng buộc vật lý chặt như nhau.

**Giải thích đúng kỹ thuật:** Migration `V12` cho thấy mô hình rất rõ về mặt logic: `run_id` làm đầu mối cho portfolio timeline và closed trades. Nhưng spec 20 nhấn mạnh Marcus có nhiều relation logic hơn FK chặt. Khi bảo vệ, nên nói đây là “run header + history children keyed by run_id” và tránh gợi ý rằng mọi liên kết đều đang được enforce bằng FK vật lý nếu chưa có bằng chứng tương ứng trong migration/entity hiện tại.

**Câu chốt khi bảo vệ:** Nói đúng mức enforcement làm phần backtest persistence đáng tin hơn nói quá mức.

### ERD 20 — Read path từ backtest upload đến analytics đi qua đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi “upload backtest xong thì dữ liệu này được đọc lại ở đâu?”, nên bám ERD nào để trả lời?

**Ví dụ như cho người 10 tuổi:** Em nộp bảng điểm mới cho nhà trường, rồi bảng đó được phòng đào tạo và bảng xếp hạng học sinh dùng lại để hiển thị.

**Giải thích đúng kỹ thuật:** `UploadBotBacktestResultUseCase` ghi `bot_backtest_runs` cùng history liên quan, rồi gọi refresh leaderboard metrics. `GetBotAnalyticsUseCase` đọc latest run qua `botBacktestPort.findLatestRun(botId)` rồi dựng `historicalCurve`, `historicalTradeStats` từ dữ liệu history. `BotDiscoveryReadAdapter` và `LeaderboardMetricsCalculator` cũng dùng nhánh `HISTORICAL` như một data source. Nói cách khác, ERD backtest không đứng riêng; nó nuôi read model analytics và leaderboard.

**Câu chốt khi bảo vệ:** Backtest upload của Marcus không kết thúc ở insert DB; nó là đầu vào thật cho analytics và marketplace read path.

### ERD 21 — Vì sao `subscriptions` là điểm nối giữa business ERD và runtime ERD?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong toàn bộ backend ERD, bảng nào là điểm gặp nhau rõ nhất giữa business model và runtime connectivity?

**Ví dụ như cho người 10 tuổi:** Nó giống danh sách học sinh vừa để quản lý lớp, vừa là nơi phát thẻ ra vào cổng trường.

**Giải thích đúng kỹ thuật:** `subscriptions` vừa thể hiện business relation trader theo bot nào, vừa mang `ws_token` và `executor_connected` để runtime biết local executor nào được mở đúng luồng. Đây là lý do bảng này thường bị xem nhẹ nếu chỉ nghĩ theo góc nhìn “join user-bot”, nhưng lại rất quan trọng nếu nhìn từ trust boundary và delivery path. Nó là cầu nối giữa platform business state và executor runtime identity.

**Câu chốt khi bảo vệ:** `subscriptions` là bảng có tính lai cao nhất: vừa là quan hệ nghiệp vụ, vừa là entry point cho executor connectivity.

### ERD 22 — Với hội đồng, nên gọi đây là physical ERD hay logical ERD?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu bị bắt buộc chọn một tên, em nên gọi sơ đồ này là physical ERD hay logical ERD?

**Ví dụ như cho người 10 tuổi:** Có sơ đồ ngôi nhà để xin phép xây và có sơ đồ chụp đúng các phòng đã xây xong. Đôi khi em đang cầm một bản lai giữa hai thứ đó.

**Giải thích đúng kỹ thuật:** Câu an toàn và đúng là: “Đây là ERD rút gọn, đọc theo current persistence model, trong đó em phân biệt rõ quan hệ vật lý có bằng chứng FK với quan hệ logic theo business key.” Tức là không tự nhốt mình vào một chữ “pure physical” nếu nhiều relation là logical key link, nhưng cũng không gọi hoàn toàn logical nếu sơ đồ vẫn bám entity/migration thật. Đây là cách trả lời vừa chính xác vừa dễ phòng thủ.

**Câu chốt khi bảo vệ:** Tên gọi đúng nhất là ERD bám current persistence, có chú thích rõ đâu là FK thật và đâu là relation logic.

### ERD 23 — SQLite executor gần event-sourcing đến mức nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có thể gọi local executor là event-sourced hoàn toàn không?

**Ví dụ như cho người 10 tuổi:** Nếu em vừa có nhật ký từng sự kiện, vừa có một tờ tổng kết trạng thái hiện tại, thì đó chưa phải kiểu “chỉ cần nhật ký là đủ” hoàn toàn.

**Giải thích đúng kỹ thuật:** SQLite executor có màu sắc event-sourcing ở chỗ `execution_events` là append-only log, có sequence và có replay/recovery logic. Nhưng nó không thuần event-sourced vì vẫn giữ `execution_signals` như snapshot table cập nhật trạng thái hiện tại, cộng thêm `execution_acks`, `outbound_execution_events`, `recovery_state` như outbox/metadata. Vì vậy nên gọi nó là “snapshot + append-only event log + outbox”, sẽ chính xác hơn.

**Câu chốt khi bảo vệ:** Local executor của Marcus học được lợi ích của event log, nhưng không biến toàn bộ runtime thành event store thuần túy.

### ERD 24 — Từ ERD hiện tại, tuyệt đối không nên overclaim điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nhìn riêng ERD và schema, những claim nào là nguy hiểm nhất nếu em lỡ nói quá?

**Ví dụ như cho người 10 tuổi:** Thấy sơ đồ nhà có nhiều ổ khóa không có nghĩa là nhà đã được thử chống trộm tuyệt đối ngoài đời.

**Giải thích đúng kỹ thuật:** Không nên overclaim rằng backend có full FK graph chặt giữa mọi bảng, rằng SQLite local chắc chắn enforce mọi FK như PostgreSQL, rằng `raw_events` đồng nghĩa với exactly-once processing, hoặc rằng session/routing đã production-grade multi-pod chỉ vì có `ws_token` và vài bảng liên quan. ERD chỉ cho thấy cấu trúc và một phần invariants. Tính đúng đắn runtime còn cần bằng chứng từ code path, test và hành vi vận hành.

**Câu chốt khi bảo vệ:** ERD là chứng cứ mạnh về cấu trúc dữ liệu, nhưng không phải giấy phép để nói quá về mọi semantics runtime.

### Sơ đồ ERD 03 — Analytics, dry-run và leaderboard cluster

Lưu ý khi nói trên slide: cụm này là `read/analytics cluster`, không phải write-model lõi của `signals/subscriptions`. Nó gom ba dòng dữ liệu khác nhau: `DRY_RUN`, `HISTORICAL`, và `leaderboard projection`.

```mermaid
erDiagram
    BOT_DRY_RUN_PORTFOLIOS {
        string id PK
        string bot_id
        string data_source
        datetime timestamp
        decimal equity
    }

    BOT_DRY_RUN_POSITIONS {
        string id PK
        string bot_id
        string position_id
        string data_source
        string source_signal_id
        string status
    }

    BOT_DRY_RUN_CLOSED_TRADES {
        string id PK
        string bot_id
        string trade_id
        string data_source
        string entry_signal_id
        string exit_signal_id
        decimal pnl
    }

    BOT_BACKTEST_RUNS {
        string run_id PK
        string bot_id
        string run_name
    }

    BOT_HISTORICAL_PORTFOLIOS {
        string id PK
        string run_id
        string bot_id
        string data_source
        datetime timestamp
        decimal equity
    }

    BOT_HISTORICAL_CLOSED_TRADES {
        string id PK
        string run_id
        string bot_id
        string trade_id
        string data_source
        decimal pnl
    }

    BOT_LEADERBOARD_METRICS {
        string bot_id PK
        string data_source PK
        float cagr
        float sharpe
        float max_drawdown
        bigint sample_days
    }

    BOTS {
        string bot_id UK
    }

    BOTS ||--o{ BOT_DRY_RUN_PORTFOLIOS : "logical bot_id"
    BOTS ||--o{ BOT_DRY_RUN_POSITIONS : "logical bot_id"
    BOTS ||--o{ BOT_DRY_RUN_CLOSED_TRADES : "logical bot_id"
    BOTS ||--o{ BOT_BACKTEST_RUNS : "logical bot_id"
    BOT_BACKTEST_RUNS ||--o{ BOT_HISTORICAL_PORTFOLIOS : "logical run_id"
    BOT_BACKTEST_RUNS ||--o{ BOT_HISTORICAL_CLOSED_TRADES : "logical run_id"
    BOTS ||--o{ BOT_LEADERBOARD_METRICS : "projection by bot_id"
```

### Sơ đồ ERD 04 — Trader portfolio và observability cluster

Lưu ý khi nói trên slide: cụm này không mô tả chiến lược của bot; nó mô tả “trader đang có bao nhiêu tài khoản, số dư tổng hợp, độ tươi dữ liệu và health nhìn từ dashboard”.

```mermaid
erDiagram
    USER_PORTFOLIOS {
        string id PK
        string user_id UK
        decimal total_capital
        decimal available_balance
        int fresh_accounts_count
        int stale_accounts_count
        string data_freshness
    }

    PORTFOLIO_ACCOUNTS {
        string id PK
        string user_id
        string user_subscription_id UK
        string bot_id
        string ws_token
        decimal total
        decimal free
        decimal used
        datetime last_sync_at
        boolean is_active
    }

    PORTFOLIO_BALANCE_HISTORY {
        string id PK
        string user_id
        string user_subscription_id
        string bot_id
        string currency
        string execution_mode
        datetime snapshot_at
        decimal total
    }

    PORTFOLIO_AGGREGATE_HISTORY {
        string id PK
        string user_id
        int fresh_accounts_count
        int stale_accounts_count
        string data_freshness
        datetime snapshot_at
        decimal total
    }

    SUBSCRIPTIONS {
        string user_subscription_id UK
        string user_id
        string bot_id
        string ws_token
    }

    USERS {
        string user_id UK
    }

    USERS ||--|| USER_PORTFOLIOS : "logical user_id"
    USERS ||--o{ PORTFOLIO_ACCOUNTS : "logical user_id"
    USERS ||--o{ PORTFOLIO_BALANCE_HISTORY : "logical user_id"
    USERS ||--o{ PORTFOLIO_AGGREGATE_HISTORY : "logical user_id"
    SUBSCRIPTIONS ||--|| PORTFOLIO_ACCOUNTS : "unique user_subscription_id"
    SUBSCRIPTIONS ||--o{ PORTFOLIO_BALANCE_HISTORY : "logical subscription snapshots"
```

### Sơ đồ ERD 05 — Backend execution-sync cluster

Lưu ý khi nói trên slide: đây là cluster backend dùng cho execution-event sync, khác với SQLite cục bộ của Local Executor. Nó cho thấy backend vẫn có mô hình event/state riêng để đồng bộ, chứ không chỉ ngồi nhìn executor log từ xa.

```mermaid
erDiagram
    SIGNALS {
        string signal_id UK
        string bot_id
        string order_id
        string order_symbol
    }

    EXECUTION_EVENT {
        bigint id PK
        string event_id UK
        string signal_id
        int sequence
        string event_type
        datetime sent_at
    }

    EXECUTION_STATE {
        bigint id PK
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
        bigint version
    }

    RAW_EVENTS {
        string event_id
        string bot_id
        string correlation_id
        string type
    }

    SIGNALS ||--o{ EXECUTION_EVENT : "logical signal_id"
    SIGNALS ||--|| EXECUTION_STATE : "logical signal_id"
    RAW_EVENTS ||..o{ EXECUTION_EVENT : "adjacent audit stream, not same table"
```

### ERD 25 — Vì sao analytics cluster phải tách `DRY_RUN` và `HISTORICAL`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao trong persistence analytics của Marcus lại cố tình tách `DRY_RUN` và `HISTORICAL`, thay vì chỉ coi tất cả là “performance data”?

**Ví dụ như cho người 10 tuổi:** Điểm làm bài tập ở nhà và điểm thi thật đều là điểm, nhưng nếu trộn vào cùng một cột mà không ghi nguồn thì người xem sẽ hiểu sai mức độ tin cậy.

**Giải thích đúng kỹ thuật:** `V12__bot_backtest_results.sql` đưa `data_source='HISTORICAL'` cho nhánh backtest, trong khi các bảng dry-run được mở rộng để mang `data_source` mặc định kiểu `OUT_OF_SAMPLE`. `LeaderboardMetricsCalculator` cũng thể hiện chiến lược rõ: ưu tiên `DRY_RUN`, fallback sang `HISTORICAL`. Nghĩa là schema không chỉ lưu số liệu, mà còn lưu ngữ cảnh để read model biết đang hiển thị loại bằng chứng nào.

**Câu chốt khi bảo vệ:** Marcus tách dữ liệu không phải vì thích nhiều bảng, mà vì mỗi loại performance mang một mức ý nghĩa khác nhau.

### ERD 26 — Vì sao leaderboard dùng composite PK `(bot_id, data_source)`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Bảng `bot_leaderboard_metrics` dùng composite primary key có lợi gì?

**Ví dụ như cho người 10 tuổi:** Một học sinh có thể có bảng điểm học kỳ 1 và học kỳ 2; nếu chỉ dùng mã học sinh làm khóa chính thì một bảng sẽ đè lên bảng còn lại.

**Giải thích đúng kỹ thuật:** `V13__bot_leaderboard_metrics.sql` và `BotLeaderboardMetricsEntity` đều cho thấy khóa chính là `(bot_id, data_source)`. Mục tiêu là cho phép một bot có đồng thời metrics `DRY_RUN` và `HISTORICAL`. Điều này phù hợp với cluster analytics ở trên: leaderboard không chỉ hỏi “bot nào”, mà còn hỏi “bot đó đang được nhìn theo nguồn dữ liệu nào”.

**Câu chốt khi bảo vệ:** Composite PK ở leaderboard là cách mã hóa semantics “một bot, nhiều nguồn bằng chứng” ngay vào schema.

### ERD 27 — Vì sao `bot_dry_run_positions` và `bot_dry_run_closed_trades` phải tách?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao không gộp vị thế mở và giao dịch đã đóng vào một bảng cho gọn?

**Ví dụ như cho người 10 tuổi:** Danh sách học sinh đang ngồi trong lớp và danh sách học sinh đã tốt nghiệp đều là danh sách học sinh, nhưng hai loại thời điểm rất khác nhau.

**Giải thích đúng kỹ thuật:** `bot_dry_run_positions` lưu trạng thái đang mở hoặc vừa thay đổi gần đây: `position_id`, `current_price`, `unrealized_pnl`, `last_synced_at`, `status`. `bot_dry_run_closed_trades` lưu sự kiện đã khép lại: `trade_id`, `entry_timestamp`, `exit_timestamp`, `pnl`, `fees`, `entry_signal_id`, `exit_signal_id`. Tách hai bảng giúp read model không phải suy luận xem bản ghi nào còn sống và bản ghi nào đã kết thúc.

**Câu chốt khi bảo vệ:** Một bảng mô tả “trạng thái sống”, bảng kia mô tả “lịch sử đã chốt”; gộp chúng lại sẽ làm semantics mờ đi.

### ERD 28 — `user_portfolios` khác `portfolio_accounts` như thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu cùng nói về vốn và số dư trader, tại sao phải có cả `user_portfolios` lẫn `portfolio_accounts`?

**Ví dụ như cho người 10 tuổi:** Em vừa có sổ tổng kết tiền tiêu vặt cả tháng, vừa có sổ chi tiết từng ví nhỏ hoặc từng heo đất trong nhà.

**Giải thích đúng kỹ thuật:** `user_portfolios` là tầng tổng hợp theo user: tổng vốn, available balance, realized/unrealized PnL, threshold và freshness counters. `portfolio_accounts` đi chi tiết theo từng `user_subscription_id` và `bot_id`, giữ `ws_token`, `execution_mode`, currency, total/free/used và last sync cho từng account logic. Nói ngắn gọn: một bảng là aggregate snapshot, bảng kia là per-subscription account state.

**Câu chốt khi bảo vệ:** `user_portfolios` trả lời “trader tổng thể ra sao”, còn `portfolio_accounts` trả lời “từng luồng executor/account đang ra sao”.

### ERD 29 — Unique `user_subscription_id` ở `portfolio_accounts` đang nói điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Ràng buộc `uk_portfolio_accounts_subscription` có ý nghĩa nghiệp vụ gì?

**Ví dụ như cho người 10 tuổi:** Một thẻ học sinh chỉ nên trỏ vào đúng một hồ sơ bàn học đang dùng, chứ không nên trỏ vào hai bàn khác nhau cùng lúc.

**Giải thích đúng kỹ thuật:** `V16__portfolio_accounts_and_freshness.sql` đặt unique trên `portfolio_accounts.user_subscription_id`. Điều này cho thấy hệ thống muốn ánh xạ một subscription runtime vào một account snapshot chính, thay vì cho phép nhiều record active tranh nhau cùng một subscription identity. Đây là một ràng buộc rất hữu ích để giải thích dashboard trader không bị nhân bản account line vô tội vạ.

**Câu chốt khi bảo vệ:** Unique theo `user_subscription_id` là cách schema giữ cho một luồng theo dõi không đẻ ra nhiều account snapshot mâu thuẫn nhau.

### ERD 30 — `PortfolioReadAdapter` đang bắc cầu giữa những cluster nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu nhìn từ dashboard/trader page, adapter nào đang nối portfolio, raw events và subscriptions lại với nhau?

**Ví dụ như cho người 10 tuổi:** Giống như một cô thư ký phải nhìn cùng lúc sổ lớp, sổ điểm danh và sổ sức khỏe để trả lời “hôm nay lớp này ổn không”.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter` đọc heartbeat mới nhất từ `raw_events`, kiểm online từ executor status, lấy active subscriptions để suy ra danh sách `user_subscription_id`, rồi đọc execution logs và portfolio state tương ứng. Vì vậy trader observability không nằm trong một bảng đơn lẻ. Nó là read model tổng hợp từ subscription cluster, raw event cluster và portfolio cluster.

**Câu chốt khi bảo vệ:** Dashboard trader của Marcus là một read model ghép từ nhiều cluster, không phải chỉ là `SELECT * FROM user_portfolios`.

### ERD 31 — Vì sao backend còn có `execution_event` và `execution_state` khi executor đã có SQLite?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu Local Executor đã lưu event/state cục bộ, tại sao backend còn cần bảng `execution_event` và `execution_state` riêng?

**Ví dụ như cho người 10 tuổi:** Học sinh có vở ghi bài riêng, nhưng nhà trường vẫn cần sổ điểm và sổ đầu bài của mình để quản lý tập trung.

**Giải thích đúng kỹ thuật:** `V3__execution_event_schema.sql` cho thấy backend giữ một event log bất biến (`execution_event`) và một current-state table (`execution_state`) cho signal/order/position sync. Backend cần cụm này để có hệ quy chiếu tập trung cho dashboard, auditing, validation sequence/transition và các use case sync execution event, thay vì phụ thuộc hoàn toàn vào file SQLite của máy trader. Hai bên có mô hình riêng vì nhu cầu của chúng khác nhau.

**Câu chốt khi bảo vệ:** SQLite local phục vụ runtime trader-side; execution-sync tables ở backend phục vụ system-side visibility và validation.

### ERD 32 — `execution_event` ở backend và `execution_events` ở local có phải cùng một thing không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tên gần giống nhau dễ gây nhầm. Hai bảng này có thật sự là một bản sao của nhau không?

**Ví dụ như cho người 10 tuổi:** Hai cuốn sổ đều có tên “nhật ký hoạt động”, nhưng một cuốn do lớp tự ghi, một cuốn do văn phòng trường ghi sau khi nhận báo cáo.

**Giải thích đúng kỹ thuật:** Chúng liên quan nhưng không nên được coi là cùng một physical table chia đôi. `execution_events` ở local executor là log cục bộ gắn với runtime SQLite và recovery/outbox semantics của trader-side process. `execution_event` ở backend là event log hệ thống cho execution sync. Tên gần nhau vì cùng nói về execution event, nhưng cluster, trách nhiệm và lifecycle của hai bảng là khác.

**Câu chốt khi bảo vệ:** Tên giống không đồng nghĩa cùng một storage role; một bảng sống ở local runtime, bảng kia sống ở system-side sync model.

### ERD 33 — Telemetry nằm ở đâu trong picture lớn?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** `bot_telemetry_points` nên đứng cùng cụm nào, và vì sao nó không phải là backtest table?

**Ví dụ như cho người 10 tuổi:** Bảng theo dõi nhịp tim khi chạy bộ không phải là bảng điểm thi toán, dù cả hai đều là dữ liệu về một người.

**Giải thích đúng kỹ thuật:** `bot_telemetry_points` lưu `bot_id`, `timestamp`, equity, realized/unrealized PnL, và từ `V12` còn có `metrics_json`. Nó gần với operational telemetry và time-series observability hơn là historical backtest run. Vì vậy khi vẽ ERD, nên đặt nó cạnh dry-run/operational cluster hoặc một callout telemetry riêng, thay vì nhập thẳng vào `bot_backtest_runs` cluster.

**Câu chốt khi bảo vệ:** Telemetry của Marcus là dòng quan sát vận hành theo thời gian, không phải hồ sơ backtest lịch sử.

### ERD 34 — Cluster nào là write model, cluster nào là read model?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu phải chia các cụm ERD theo góc nhìn CQRS nhẹ, em sẽ chia sao?

**Ví dụ như cho người 10 tuổi:** Có sổ để ghi việc mới xảy ra, và có bảng tổng hợp để người khác dễ đọc. Không phải mọi chỗ đọc nhanh đều là nơi ghi đầu tiên.

**Giải thích đúng kỹ thuật:** `signals`, `subscriptions`, `raw_events`, execution sync tables và các bảng local executor gần write-model hoặc event/log model hơn, vì chúng gắn với ingest, dispatch, sync và recovery. `bot_leaderboard_metrics`, `portfolio_aggregate_history`, một phần `user_portfolios`, và các snapshot đọc ra từ `PortfolioReadAdapter` gần read-model hơn. Cụm dry-run/historical nằm ở giữa: chúng vừa nhận ghi từ sync/upload, vừa là nguồn cho analytics. Trả lời kiểu này sẽ làm hội đồng thấy em hiểu schema theo vai trò, không chỉ theo hình thức.

**Câu chốt khi bảo vệ:** ERD mạnh hơn khi em giải thích được bảng nào phục vụ ghi nhận sự thật, bảng nào phục vụ đọc nhanh sự thật đó.

### Sơ đồ ERD 06 — Signal Contract spine nối hai kho trạng thái

```mermaid
erDiagram
    SIGNALS {
        string signal_id UK
        string bot_id
        enum market_type
        enum order_type
        jsonb metadata
        jsonb policies
        text order_id
        text order_symbol
    }
    EXECUTION_STATE {
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
    }
    EXECUTION_EVENT {
        string event_id UK
        string signal_id
        int sequence
        text payload
    }
    EXECUTION_SIGNALS {
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
        json policies
        text order_id
        text order_symbol
    }
    EXECUTION_EVENTS {
        string event_id UK
        string signal_id
        int sequence
        text payload
    }

    SIGNALS ||--|| EXECUTION_STATE : "join logic theo signal_id"
    EXECUTION_STATE ||--o{ EXECUTION_EVENT : "signal_id"
    SIGNALS ||--|| EXECUTION_SIGNALS : "cross-store contract spine"
    EXECUTION_SIGNALS ||--o{ EXECUTION_EVENTS : "signal_id"
```

Ghi chú: các mũi tên nối `signals` sang `execution_state` và SQLite local là join logic theo `signal_id`, không phải FK xuyên store.

### ERD 35 — Schema của `signals` tiến hóa từ V1 đến hiện tại đang kể câu chuyện gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi “bảng `signals` của em ngay từ đầu đã như bây giờ chưa?”, nên đọc evolution của schema này như thế nào?

**Ví dụ như cho người 10 tuổi:** Lúc đầu em chỉ có phiếu báo “mua hay bán”, sau đó mới thêm ô “mua ở chợ nào”, “mua kiểu nào”, “luật hết hạn”, rồi cuối cùng thêm cả ô để ghi mã vận đơn khi món hàng thật sự được giao.

**Giải thích đúng kỹ thuật:** `V1__initial_schema.sql` cho thấy `signals` ban đầu khá tối giản: `action`, `entry`, `stop_loss`, `take_profit`, `status`, `generated_timestamp`, `metadata`. Sau đó `V2__signals_metadata_jsonb.sql` đổi `metadata` sang JSONB; `V7__add_v2_signals_fields.sql` thêm `market_type`, `order_type`; `V9__add_signal_policies.sql` thêm `policies`; `V10__add_signal_order_columns.sql` thêm `order_id`, `order_symbol`. Nghĩa là signal không còn là alert đơn giản, mà dần trở thành execution-aware contract nối SDK, backend và executor.

**Câu chốt khi bảo vệ:** Nhìn chuỗi migration là thấy Marcus đã đi từ “tín hiệu mô tả ý định” sang “tín hiệu đủ chặt để vận hành executor”.

### ERD 36 — Vì sao `metadata` và `policies` là JSONB, còn `market_type` và `order_type` vẫn là cột riêng?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cùng là dữ liệu trong signal, tại sao có cái tách thành cột chuẩn, có cái lại nhét vào JSONB?

**Ví dụ như cho người 10 tuổi:** Trên đơn xin vào lớp, tên và ngày sinh phải có ô cố định để ai cũng điền giống nhau. Còn phần “ghi chú thêm” thì để khung trống vì mỗi bạn viết khác nhau.

**Giải thích đúng kỹ thuật:** `SignalPayload` trong SDK đặt `extra="forbid"` nên contract lõi vẫn chặt, không phải JSON tự do hoàn toàn. Những field ảnh hưởng validate, routing và executor semantics như `marketType`, `orderType`, `marginMode`, `reduceOnly` được giữ thành cột hoặc enum rõ ràng trong `SignalEntity`. Ngược lại, `metadata` là namespace mở cho context chiến lược; `policies` là blob policy có cấu trúc nhưng có thể mở rộng dần. `V2__signals_metadata_jsonb.sql` và `V9__add_signal_policies.sql` cho thấy backend muốn query được JSON, nhưng không muốn biến toàn bộ schema thành EAV khó kiểm soát.

**Câu chốt khi bảo vệ:** Marcus không “thả nổi schema”; nó chỉ dùng JSONB ở đúng chỗ cần mềm, còn trường lõi vẫn giữ cứng để vận hành an toàn.

### ERD 37 — Trong `signals`, cột nào là input contract và cột nào là runtime enrichment?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Bảng `signals` là ảnh chụp nguyên xi request từ SDK hay là bản ghi đã được backend/executor bồi thêm thông tin?

**Ví dụ như cho người 10 tuổi:** Tờ phiếu ban đầu do em điền vào chỉ có thông tin em biết. Sau đó cô giáo có thể đóng thêm dấu “đã nhận”, “đã chuyển lớp”, hay ghi mã hồ sơ lên cùng tờ phiếu đó.

**Giải thích đúng kỹ thuật:** Các trường như `signalId`, `botId`, `action`, `symbol`, `marketType`, `orderType`, `entry`, `stopLoss`, `takeProfit`, `amount`, `leverage`, `generatedTimestamp`, `timeframe`, `metadata`, `policies` về bản chất đến từ signal contract. Nhưng `status` có thể được backend đặt mặc định `RECEIVED` rồi nâng lên `ACKNOWLEDGED`; `order_id`, `order_symbol` được thêm trong `V10` để nối sang execution wiring/reporting. Vì vậy `signals` là hybrid record: vừa là command đã được chấp nhận, vừa là nơi giữ một phần trạng thái giao hàng xuống executor.

**Câu chốt khi bảo vệ:** `signals` không chỉ là bản sao request đầu vào; nó là bản ghi nghiệp vụ đã bắt đầu sống cùng runtime.

### ERD 38 — Vì sao `signal_id` là xương sống join xuyên PostgreSQL và SQLite?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu phải chọn một khóa đi xuyên SDK, backend, Kafka, WebSocket và local executor thì tại sao lại là `signal_id`?

**Ví dụ như cho người 10 tuổi:** Mỗi kiện hàng có một mã duy nhất. Dù kiện hàng đi qua kho trung tâm, xe tải hay cửa hàng nhận, mọi người đều bám vào đúng một mã đó để biết đang nói về cùng món đồ.

**Giải thích đúng kỹ thuật:** `SignalEntity` có `signalId` unique ở backend; `execution_state` và `execution_event` ở PostgreSQL bám theo `signal_id`; SQLite local dùng `execution_signals.signal_id` unique và `execution_events(signal_id, sequence)`. Không có FK xuyên store, nhưng `signal_id` đóng vai trò canonical trace key để dedup, replay, reconciliation và đọc log chéo hệ. Nếu thiếu trục này, hệ thống sẽ phải ghép bằng `order_id`, timestamp hoặc payload, rất dễ sai khi reconnect và recovery.

**Câu chốt khi bảo vệ:** Trong Marcus, `signal_id` chính là sợi chỉ đỏ nối mọi lớp trạng thái lại với nhau.

### Sơ đồ ERD 07 — Subscription-scoped auth và audit cluster

```mermaid
erDiagram
    USERS {
        string user_id UK
    }
    SUBSCRIPTIONS {
        string user_subscription_id UK
        string user_id
        string bot_id
        string ws_token
        string status
        bool executor_connected
    }
    RAW_EVENTS {
        string event_id
        string bot_id
        string user_subscription_id
        string idempotency_key
        long sequence_no
        string source_conn_id
        timestamp received_at
    }
    PORTFOLIO_ACCOUNTS {
        string user_subscription_id UK
        string user_id
        string bot_id
        string ws_token
        string execution_mode
        timestamp last_sync_at
    }

    USERS ||--o{ SUBSCRIPTIONS : "user_id"
    SUBSCRIPTIONS ||--o{ RAW_EVENTS : "ownership sau V21"
    SUBSCRIPTIONS ||--|| PORTFOLIO_ACCOUNTS : "unique user_subscription_id"
```

Ghi chú: `ExecutorSessionRegistry` cố ý không được vẽ vào ERD này vì nó là runtime in-memory registry, không phải bảng persisted.

### ERD 39 — Vì sao `ExecutorSessionRegistry` phải đứng ngoài ERD persisted?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu trong code có `ExecutorSessionRegistry`, tại sao không đưa nó vào ERD như một “bảng session”?

**Ví dụ như cho người 10 tuổi:** Bảng điểm là giấy cất trong tủ. Còn danh sách cô giáo đang cầm lúc điểm danh chỉ là tờ giấy dùng tạm trong giờ học, hết buổi là bỏ.

**Giải thích đúng kỹ thuật:** `ExecutorSessionRegistry` là một cụm `ConcurrentHashMap` trong bộ nhớ tiến trình, giữ `wsToken -> session`, `botId -> set<wsToken>`, `sessionId -> wsToken`, và áp chính sách một session cho mỗi `wsToken`. Nó hỗ trợ broadcast và cleanup sống, nhưng không phải persistent store, không có migration, không có durability, và bản thân file còn ghi rõ giới hạn multi-instance. Nếu vẽ nó như bảng DB, người xem sẽ hiểu sai rằng backend đã có distributed session registry hoặc HA session store.

**Câu chốt khi bảo vệ:** Session registry là runtime control-plane state, không phải persistence model.

### ERD 40 — `V21` thêm `user_subscription_id` vào `raw_events` để sửa mù điểm gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** `raw_events` đã có `bot_id`, tại sao còn phải thêm `user_subscription_id` ở `V21__scope_raw_executor_events_to_subscription.sql`?

**Ví dụ như cho người 10 tuổi:** Nhiều bạn có thể cùng học một lớp, nên chỉ ghi “lớp 7A” chưa đủ biết cuốn vở này là của bạn nào. Phải ghi thêm tên chủ sở hữu.

**Giải thích đúng kỹ thuật:** Một bot có thể có nhiều trader subscribe và chạy executor riêng. Nếu log chỉ gắn `bot_id`, execution log của các trader cùng bot sẽ lẫn vào nhau, không đủ để tách ownership. Chính `V21` ghi rõ “Ownership is needed because several traders can run an executor for the same bot.” Sau migration này, `raw_events` không còn chỉ là stream theo bot, mà có thêm lớp scope theo subscription để query log, heartbeat và audit đúng người dùng mà không phá semantics bot-level cũ.

**Câu chốt khi bảo vệ:** `bot_id` nói “sự kiện thuộc chiến lược nào”, còn `user_subscription_id` mới nói “sự kiện thuộc trader nào”.

### ERD 41 — Nhìn index của `raw_events`, có thể suy ra những read path nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu chưa nhìn code service mà chỉ nhìn schema và repository của `raw_events`, em đọc ra được hành vi hệ thống nào?

**Ví dụ như cho người 10 tuổi:** Nhìn cách một thư viện dán nhãn lên ngăn tủ là biết họ hay tìm sách theo tên, theo mã lớp, hay theo ngày mượn trả.

**Giải thích đúng kỹ thuật:** `idx_raw_events_bot_idempotency` cho biết có dedup theo `(bot_id, idempotency_key)`. `idx_raw_events_sequence` và query `findByBotIdAndSequenceRange` cho thấy có replay/projection theo thứ tự sequence của bot. `idx_raw_events_correlation_id` phục vụ truy vết debug xuyên hệ. `idx_raw_events_subscription_received_at` cộng với `findSubscriptionExecutionLogs(...)` cho thấy có read path audit theo trader subscription. Thêm `received_at`, `source_conn_id`, heartbeat query là đủ thấy `raw_events` là append-only table được đọc thật nhiều kiểu, không phải log trang trí.

**Câu chốt khi bảo vệ:** Chỉ cần nhìn index đúng là đã đọc ra được use case vận hành của bảng log.

### ERD 42 — `sequence_no` ở `raw_events` là đồng hồ toàn hệ hay chỉ là thứ tự trong một bot?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi thấy `sequence_no`, có được hiểu đó là thứ tự toàn cục của toàn bộ hệ thống không?

**Ví dụ như cho người 10 tuổi:** Số báo danh trong từng lớp chỉ giúp xếp thứ tự trong lớp đó, chứ không thể đem so với số báo danh lớp khác để kết luận ai “đến sau hơn”.

**Giải thích đúng kỹ thuật:** `SpringDataRawEventRepository` có `getMaxSequenceForBot(botId)` và các query replay cũng bám theo `botId + sequenceNo`, nên sequence này là monotonic theo bot stream, không phải global event clock cho mọi bot. Điều đó phù hợp với mô hình nhiều bot phát độc lập. Nếu hội đồng hỏi “sao không dùng một sequence toàn hệ?”, câu trả lời là bài toán thật cần ordering cục bộ đủ để replay/projection cho từng bot, không nhất thiết phải ép tất cả bot vào một đồng hồ chung đắt đỏ hơn.

**Câu chốt khi bảo vệ:** `sequence_no` đang giải bài toán ordering theo stream bot, chưa phải total order của toàn nền tảng.

### ERD 43 — Vì sao `wsToken` được persist ở backend nhưng exchange credential của trader thì không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nhìn riêng ở mức schema, làm sao chứng minh backend có giữ `wsToken` nhưng không biến thành nơi custody exchange key của trader?

**Ví dụ như cho người 10 tuổi:** Trường học có thể giữ thẻ vào cổng của học sinh, nhưng không giữ chìa khóa két sắt trong nhà từng bạn.

**Giải thích đúng kỹ thuật:** `subscriptions.ws_token` là persisted credential để backend map subscription active với executor handshake; `ExecutorHandshakeInterceptor` còn lấy `Authorization: Bearer <wsToken>` trước khi `ExecutorWebSocketHandler` kiểm tra HMAC handshake và lookup `botId + wsToken`. Thậm chí `portfolio_accounts` còn giữ bản sao `ws_token` ở read model subscription-level. Nhưng theo `23-credential-ownership.md`, exchange API key/secret chỉ nằm ở local executor env như `SYSTEM_WS_TOKEN`, `EXCHANGE_API_KEY`, `EXCHANGE_API_SECRET` và không có bảng backend nào chứng minh lưu chúng. Đó là khác biệt giữa routing credential và custody credential.

**Câu chốt khi bảo vệ:** Backend có giữ chìa khóa vào kênh liên lạc, nhưng không giữ chìa khóa giao dịch của trader.

### ERD 44 — Vì sao `execution_state` ở backend và `execution_signals` ở local không phải dữ liệu trùng thừa?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cả backend lẫn local executor đều có snapshot theo `signal_id`; vậy tại sao không xem đây là duplication xấu?

**Ví dụ như cho người 10 tuổi:** Một bản điểm nằm ở phòng giáo vụ, một bản theo dõi nằm ngay trong lớp. Hai bản có thể giống vài cột, nhưng phục vụ hai nơi quyết định khác nhau.

**Giải thích đúng kỹ thuật:** `execution_state` trong PostgreSQL là server-side projection cho vòng sync/query/replay-response của backend. `execution_signals` trong SQLite local là working snapshot gần nơi đặt lệnh thật, đi cùng `execution_events`, `execution_acks`, `recovery_state` để dedup và crash recovery. Local snapshot là nơi executor có thể tiếp tục làm việc ngay cả khi backend hay mạng gặp sự cố; backend snapshot lại phục vụ quan sát và đồng bộ phía platform. Nếu gộp một bên vào bên kia, Marcus sẽ tự phá trust boundary và giảm khả năng autonomous recovery.

**Câu chốt khi bảo vệ:** Hai snapshot giống nhau về khóa nhưng khác nhau về quyền sở hữu và mục đích vận hành.

### ERD 45 — Vì sao `raw_events.payload` là JSONB còn `execution_event.payload` chỉ là TEXT?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có phải schema đang thiếu nhất quán khi một bảng log dùng JSONB còn bảng kia chỉ dùng TEXT?

**Ví dụ như cho người 10 tuổi:** Có cuốn sổ được làm để tra cứu nhiều kiểu nên phải chia ô cẩn thận; có cuốn chỉ cần lưu nguyên bức thư để đọc lại, không nhất thiết tách từng chữ thành cột.

**Giải thích đúng kỹ thuật:** `raw_events` là append-only audit table chịu nhiều read path: dedup, replay, correlation debug, subscription log, heartbeat lookup. Vì thế `payload` được để JSONB trong `RawEventEntity` để backend có khả năng query và giữ envelope phong phú hơn. Ngược lại, `execution_event` trong `V3__execution_event_schema.sql` lưu `payload` dạng TEXT và `ExecutionEventEntity` deserialize khi cần, vì mục tiêu chính là giữ immutable event log theo `signal_id + sequence` và phát lại cho replay/sync hơn là chạy query JSON sâu thường xuyên. Khác kiểu lưu ở đây phản ánh khác nhu cầu đọc, không phải bất cẩn.

**Câu chốt khi bảo vệ:** Cùng là log, nhưng `raw_events` là log để tra cứu rộng còn `execution_event` nghiêng về event history theo signal.

### ERD 46 — `V16` đang nói gì về việc portfolio chuyển từ cấp user sang cấp subscription?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đọc `V16__portfolio_accounts_and_freshness.sql`, em thấy kiến trúc portfolio đã thay đổi theo hướng nào?

**Ví dụ như cho người 10 tuổi:** Lúc đầu trường chỉ có một bảng tổng kết cho mỗi học sinh. Sau này mới tách thành từng lớp, từng môn rồi cuối ngày mới cộng ngược lên thành bảng tổng chung.

**Giải thích đúng kỹ thuật:** `user_portfolios` là aggregate cũ theo `user_id`, mỗi user một dòng. `V16` thêm `portfolio_accounts` unique theo `user_subscription_id`, rồi `portfolio_aggregate_history` và các cột freshness để hệ thống nhìn được từng tài khoản/executor subscription riêng. Migration còn có đoạn backfill legacy từ `user_portfolios` sang `portfolio_accounts`, chứng tỏ đây là một schema transition có chủ đích chứ không phải mô hình ngay từ đầu. Vì vậy khi vẽ ERD, `user_portfolios` nên được đọc như aggregate projection, còn `portfolio_accounts` mới là bước tiến về mô hình per-subscription thực tế hơn.

**Câu chốt khi bảo vệ:** Portfolio của Marcus đã đi từ “một user một tổng số” sang “nhiều subscription rồi mới tổng hợp lại”.

### Sơ đồ ERD 08 — ACK, replay và recovery reliability cluster

```mermaid
erDiagram
    SIGNALS {
        string signal_id UK
        string status
        text order_id
        text order_symbol
    }
    RAW_EVENTS {
        string event_id
        string bot_id
        string user_subscription_id
        string type
        long sequence_no
    }
    EXECUTION_EVENT {
        string event_id UK
        string signal_id
        int sequence
        text payload
    }
    EXECUTION_STATE {
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
    }
    EXECUTION_SIGNALS {
        string signal_id UK
        string signal_state
        string order_state
        string position_state
        int last_sequence
    }
    EXECUTION_EVENTS {
        string event_id UK
        string signal_id
        int sequence
        text payload
    }
    EXECUTION_ACKS {
        string event_id UK
        string signal_id
        string status
        int delivery_attempts
    }
    RECOVERY_STATE {
        string signal_id PK
        int bootstrap_sequence
        timestamp recovered_at
    }

    SIGNALS ||--|| EXECUTION_STATE : "backend snapshot theo signal_id"
    EXECUTION_STATE ||--o{ EXECUTION_EVENT : "rebuildable từ event history"
    EXECUTION_SIGNALS ||--o{ EXECUTION_EVENTS : "local append-only events"
    EXECUTION_EVENTS ||--o{ EXECUTION_ACKS : "ACK pending delivery"
    EXECUTION_SIGNALS ||--o| RECOVERY_STATE : "bootstrap marker"
```

Ghi chú: `signal_ack` không đi qua `execution_acks`; bảng `execution_acks` phục vụ ACK cho `execution_event`, còn `signal_ack` chỉ cập nhật trạng thái signal ở backend.

### ERD 47 — `signal_ack` khác `execution_ack` ở đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cả hai đều gọi là ACK, vậy `signal_ack` và `execution_ack` đang xác nhận hai việc khác nhau như thế nào?

**Ví dụ như cho người 10 tuổi:** Một lần em nói “em đã nhận được đề bài”, còn một lần khác em nói “em đã làm xong từng bước trong bài và gửi kết quả lại”. Hai câu đều là xác nhận, nhưng không xác nhận cùng một mức công việc.

**Giải thích đúng kỹ thuật:** `signal_ack` là frame nhẹ mà executor gửi ngay khi đã nhận frame `signal`; backend dùng nó để cập nhật `signals.status` sang `ACKNOWLEDGED`. Nó không chứng minh lệnh đã được đặt hay fill. Ngược lại, `execution_ack` là phản hồi cho frame `execution_event` trong nhánh event-sync, do `ExecutorEventEventHandler` gửi sau khi `SyncExecutionEventUseCase` chấp nhận hoặc từ chối event theo sequence/state transition. Vì vậy, một ACK nói về delivery của signal, ACK kia nói về acceptance của event runtime.

**Câu chốt khi bảo vệ:** ACK trong Marcus không có một nghĩa duy nhất; phải nói rõ đang ACK việc nhận tín hiệu hay ACK việc đồng bộ event thực thi.

### ERD 48 — Vì sao `execution_acks` ở local lại xóa row sau khi giao thành công?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `execution_acks` không giữ lịch sử ACK mãi mãi mà `mark_ack_delivered()` lại xóa row?

**Ví dụ như cho người 10 tuổi:** Có một khay thư đi mà em chỉ dùng để giữ những phong bì còn chờ bưu tá lấy. Khi thư đã gửi xong thì em bỏ nó ra khỏi khay, chứ không bắt khay chờ thư biến thành tủ lưu trữ lâu dài.

**Giải thích đúng kỹ thuật:** Trong `local_store.py`, `execution_acks` là delivery outbox cho ACK còn pending, không phải immutable audit log. `store_ack()` chèn ACK nếu chưa có, `get_pending_acks()` lấy các row `OK/ERROR`, và `mark_ack_delivered()` xóa row khi giao thành công. Lịch sử lâu dài của runtime vẫn nằm ở `execution_events` hoặc các log backend, còn `execution_acks` chỉ là hàng đợi độ tin cậy ngắn hạn. Nếu hiểu nhầm nó là audit table, người xem sẽ kỳ vọng semantics giữ lịch sử mà implementation hiện tại không hề hướng tới.

**Câu chốt khi bảo vệ:** `execution_acks` là outbox tạm thời cho việc giao ACK, không phải sổ cái lịch sử ACK vĩnh viễn.

### ERD 49 — Khi cần replay, nên đọc `execution_event` hay `raw_events`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu executor cần kéo lại lịch sử theo `signal_id`, bảng nguồn phù hợp hơn là `execution_event` hay `raw_events`?

**Ví dụ như cho người 10 tuổi:** Nếu em muốn dựng lại diễn biến của một bài toán, em đọc vở lời giải theo từng bước. Còn nếu em muốn biết ai đã gọi điện, lúc nào, bằng máy nào, em đọc sổ tổng đài.

**Giải thích đúng kỹ thuật:** `EventHistoryController` và `ExecutionEventPort` phục vụ replay theo `signalId` và dải `sequence`, nên `execution_event` là event history gần nhu cầu state replay hơn. `raw_events` lại thiên về audit/executor activity log: có `bot_id`, `user_subscription_id`, `source_conn_id`, `correlation_id`, `received_at`, và nhiều query log theo subscription hoặc heartbeat. Nói ngắn gọn, `execution_event` trả lời “những transition nào của signal đã được chấp nhận”, còn `raw_events` trả lời “thông điệp nào đã đi qua hệ thống và thuộc ownership nào”.

**Câu chốt khi bảo vệ:** Replay state machine nên bám `execution_event`; audit vận hành rộng nên bám `raw_events`.

### ERD 50 — `/api/executor/recovery` khác `/api/executor/events` như thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Hai endpoint recovery và history của backend có vẻ cùng phục vụ khôi phục, nhưng thực ra chia vai ra sao?

**Ví dụ như cho người 10 tuổi:** Một thầy cô cho em tờ giấy tóm tắt “bài này đang làm dở tới bước mấy”, còn một thầy cô khác đưa cả tập bài giải chi tiết từ đầu đến giờ. Cả hai đều giúp em học lại, nhưng mức độ chi tiết khác nhau.

**Giải thích đúng kỹ thuật:** `POST /api/executor/recovery` trả về snapshot recovery theo danh sách `signalIds`, gồm `lastSequence`, `signalState`, `orderState`, `positionState`, `lastEventTime`, `closedAt`. `GET /api/executor/events` lại trả paginated event history theo `signalId`, `fromSequence`, `limit`. Về mặt mô hình, recovery endpoint cho “ảnh chụp hiện tại”, còn events endpoint cho “băng ghi hình từng bước”. Một recovery flow tốt có thể dùng cả hai: snapshot để biết đang ở đâu, history để rebuild hoặc kiểm chứng state.

**Câu chốt khi bảo vệ:** Recovery snapshot và event history bổ sung cho nhau; một cái cho trạng thái hiện tại, một cái cho diễn biến theo thời gian.

### ERD 51 — Vì sao `execution_state` là projection có thể rebuild từ `execution_event`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao backend lại dám sửa hoặc rebuild `execution_state` thay vì xem nó là chân lý bất biến?

**Ví dụ như cho người 10 tuổi:** Bảng tổng kết điểm có thể được tính lại từ từng bài kiểm tra nếu em phát hiện bảng cộng nhầm. Bài kiểm tra gốc là bằng chứng gốc; bảng tổng kết chỉ là bản cộng nhanh để xem cho tiện.

**Giải thích đúng kỹ thuật:** `SyncExecutionEventUseCase` có `loadCurrentStateWithRepair(...)`, `reconcilePersistedState(...)` và `rebuildState(...)` từ danh sách `executionEventPort.findBySignalIdOrderBySequence(...)`. Điều đó cho thấy `execution_state` là current-state projection được sửa lại nếu lệch với event history. Nó vẫn rất quan trọng cho query nhanh và recovery snapshot, nhưng không nên được trình bày như immutable truth độc lập với `execution_event`. Chính khả năng rebuild này là dấu hiệu rõ rằng design đang thiên về event-derived snapshot.

**Câu chốt khi bảo vệ:** `execution_state` đáng tin vì có thể tính lại từ event history, không phải vì nó tự thân bất khả sai.

### ERD 52 — Sequence ở backend `execution_event` đang được enforce theo cách nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Với backend `execution_event`, thứ tự `sequence` được DB giữ hộ hay chủ yếu do application use case giữ?

**Ví dụ như cho người 10 tuổi:** Có lớp mà cô giáo kiểm tra số thứ tự từng bài trước khi cho vào cặp, chứ chiếc cặp không có khóa đặc biệt để tự từ chối bài bỏ sai vị trí.

**Giải thích đúng kỹ thuật:** `V3__execution_event_schema.sql` cho thấy backend có unique mạnh trên `event_id`, nhưng chỉ có index thường trên `(signal_id, sequence)`, không phải unique constraint. Việc đòi `expectedSequence = lastSequence + 1` nằm trong `SyncExecutionEventUseCase`, tức là invariant sequence được kiểm ở tầng application bằng lock theo `signalId`, load current state, và validation transition. Nghĩa là backend sequence-ordering hiện tại là app-enforced nhiều hơn DB-enforced. Đó là chi tiết nhỏ nhưng rất đáng nói khi hội đồng hỏi mức độ cứng của invariant.

**Câu chốt khi bảo vệ:** Ở backend, sequence đúng hiện được bảo vệ chủ yếu bằng use case và lock theo signal, không phải chỉ bằng constraint SQL.

### ERD 53 — Vì sao local SQLite lại mạnh tay hơn với `UNIQUE(signal_id, sequence)`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao ở local executor lại có ràng buộc chặt hơn backend cho sequence event?

**Ví dụ như cho người 10 tuổi:** Ở bàn làm bài của em, cô bắt xếp từng tờ đúng thứ tự ngay tại chỗ để tránh em làm lặp hoặc bỏ sót. Còn ở phòng tổng hợp, thầy cô có thể linh hoạt hơn vì còn có người kiểm tra lại bằng tay.

**Giải thích đúng kỹ thuật:** `LocalExecutionStore` định nghĩa `execution_events.event_id` unique và `UNIQUE(signal_id, sequence)`. Đây là hàng rào rất thực dụng vì local executor là nơi chịu crash/retry/reconnect trực tiếp; nếu để sequence lỏng hơn, replay và recovery cục bộ sẽ nhiễu ngay. Ngược lại backend còn có `SyncExecutionEventUseCase` để repair từ persisted events. Nói cách khác, local store phải cứng hơn vì nó là working state sát runtime, nơi một duplicate sequence có thể dẫn tới áp event hai lần hoặc sai phase phục hồi.

**Câu chốt khi bảo vệ:** Local SQLite chặt hơn vì nó đang bảo vệ runtime state ngay tại nơi rủi ro reconnect/crash xảy ra.

### Sơ đồ ERD 09 — Liveness, ownership và freshness không nằm cùng một chỗ

```mermaid
erDiagram
    SUBSCRIPTIONS {
        string user_subscription_id UK
        string user_id
        string bot_id
        string ws_token
        string status
        bool executor_connected
    }
    RAW_EVENTS {
        string user_subscription_id
        string type
        timestamp received_at
    }
    PORTFOLIO_ACCOUNTS {
        string user_subscription_id UK
        string ws_token
        timestamp last_sync_at
        bool is_active
    }
    USER_PORTFOLIOS {
        string user_id UK
        int fresh_accounts_count
        int stale_accounts_count
        string data_freshness
    }
    PORTFOLIO_AGGREGATE_HISTORY {
        string user_id
        int fresh_accounts_count
        int stale_accounts_count
        string data_freshness
        timestamp snapshot_at
    }

    SUBSCRIPTIONS ||--o{ RAW_EVENTS : "ownership / heartbeat / audit"
    SUBSCRIPTIONS ||--|| PORTFOLIO_ACCOUNTS : "subscription-level account"
    PORTFOLIO_ACCOUNTS }o--|| USER_PORTFOLIOS : "aggregate lên user"
    USER_PORTFOLIOS ||--o{ PORTFOLIO_AGGREGATE_HISTORY : "time series aggregate"
```

Ghi chú: Redis TTL marker `marcus:executor:online:{wsToken}` và `ExecutorSessionRegistry` là runtime sidecar, không phải bảng trong ERD persisted này.

### ERD 54 — “Executor online” thực ra đang nằm ở đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi một câu tưởng đơn giản là “executor đang online thì xem ở bảng nào?”, câu trả lời đúng là gì?

**Ví dụ như cho người 10 tuổi:** Muốn biết một bạn còn ở trường hay không, em có thể nhìn sổ điểm danh, camera cổng, hay tin nhắn vừa gửi. Mỗi chỗ cho một góc nhìn khác nhau, nhưng không có chỗ nào một mình đủ cho mọi tình huống.

**Giải thích đúng kỹ thuật:** Trong Marcus không có một bảng duy nhất giữ toàn bộ liveness truth. Có `subscriptions.executor_connected` là cờ persisted; có Redis TTL qua `ExecutorOnlineStatusPort`/`RedisExecutorOnlineStatusAdapter` để trả lời online ngắn hạn; có `raw_events` loại `heartbeat` để làm audit timestamp; và có `ExecutorSessionRegistry` in-memory để routing session sống. Vì vậy, câu trả lời trung thực là online-state đang được tách thành nhiều lớp: routing live, TTL liveness, persisted sticky flag và audit evidence.

**Câu chốt khi bảo vệ:** “Online” trong Marcus là một khái niệm đa lớp, không phải một cột duy nhất trong database.

### ERD 55 — `executor_connected`, Redis online marker và heartbeat raw event khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Ba tín hiệu này đều liên quan kết nối, vậy chúng khác nhau về semantics ở đâu?

**Ví dụ như cho người 10 tuổi:** Một ô checkbox nói “bạn này từng vào lớp”, một đồng hồ cát nói “bạn này vừa có mặt cách đây vài giây”, còn camera ghi hình cho biết thời điểm cụ thể bạn đi ngang qua cửa.

**Giải thích đúng kỹ thuật:** `subscriptions.executor_connected` là cờ persisted được bật/tắt khi handler mark connect/disconnect, nhưng có thể stale nếu client chết xấu. Redis online marker là TTL liveness ngắn hạn theo `wsToken`; nếu heartbeat ngừng, key tự expire dù không có clean disconnect. `raw_events` loại `heartbeat` lại là audit trail có timestamp, phục vụ health/read path chứ không phải online flag tức thời duy nhất. Vì thế ba tín hiệu này bổ sung cho nhau: một cái tiện query business, một cái tốt cho liveness real-time, một cái tốt cho điều tra sau sự cố.

**Câu chốt khi bảo vệ:** Cùng nói về “kết nối”, nhưng mỗi nguồn đang tối ưu cho một câu hỏi khác nhau.

### ERD 56 — `data_freshness` của portfolio có phải là liveness không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `user_portfolios.data_freshness = FRESH`, có được suy ra executor đang online hay vừa heartbeat xong không?

**Ví dụ như cho người 10 tuổi:** Điểm số trên bảng vừa mới được cập nhật không có nghĩa là học sinh đó vẫn đang ngồi trong lớp ngay lúc này.

**Giải thích đúng kỹ thuật:** Không. `V16__portfolio_accounts_and_freshness.sql` và `PortfolioReadAdapter` cho thấy freshness của portfolio là khái niệm read-model: đếm `fresh_accounts_count`, `stale_accounts_count`, nhìn `last_sync_at`, rồi tổng hợp lên `user_portfolios` và `portfolio_aggregate_history`. Nó nói dữ liệu tài khoản còn mới hay đã cũ theo nhịp sync, chứ không phải liveness của session WebSocket tại thời điểm hiện tại. Một executor có thể đang online nhưng chưa sync balance đủ mới; hoặc đang offline nhưng dữ liệu vừa sync cách đây ít phút vẫn còn FRESH.

**Câu chốt khi bảo vệ:** Freshness là độ mới của dữ liệu portfolio, không phải trạng thái sống/chết của kết nối executor.

### ERD 57 — Vì sao `subscriptions` và `portfolio_accounts` cùng giữ `ws_token`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có phải việc lặp `ws_token` ở hai bảng là dư thừa schema?

**Ví dụ như cho người 10 tuổi:** Một mã thẻ học sinh vừa nằm ở sổ điểm danh chính, vừa nằm ở tờ theo dõi mượn sách. Hai chỗ cùng giữ một mã vì hai chỗ phục vụ hai công việc khác nhau.

**Giải thích đúng kỹ thuật:** `subscriptions.ws_token` là credential gốc cho handshake/routing của subscription active. `portfolio_accounts.ws_token` xuất hiện trong `V16` như một phần read model account-per-subscription, giúp những path portfolio/freshness/account sync có thể giữ ngữ cảnh subscription-level ngay trong cụm dữ liệu tài khoản. Đây không nên bị kể là normal form hoàn hảo tuyệt đối; nó là denormalized read-model copy có chủ đích. Khi bảo vệ, nên gọi nó là bản sao phục vụ query/read context chứ không phải nguồn gốc credential duy nhất.

**Câu chốt khi bảo vệ:** Một `ws_token` là nguồn gốc routing, còn một `ws_token` là bản sao ngữ cảnh trong read model portfolio.

### ERD 58 — Khi hỏi “lệnh đã thực sự chạy chưa?”, bảng nào đáng tin ở từng thời điểm?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu có network split hoặc executor sập nửa chừng, nên tin bảng nào trước để biết lệnh đã thực sự được đặt hay fill hay chưa?

**Ví dụ như cho người 10 tuổi:** Nếu bưu điện báo “đã nhận gói hàng” mà em chưa chắc người nhận đã nhận thật, em phải nhìn thêm biên nhận giao hàng hoặc hỏi trực tiếp người giao cuối cùng.

**Giải thích đúng kỹ thuật:** `signals.status = ACKNOWLEDGED` chỉ chứng minh executor đã nhận signal. `execution_state` backend cho biết event-sync phía platform đang thấy gì, nhưng live path đó chưa phải lúc nào cũng khép kín tuyệt đối. Ở runtime sự cố, local `execution_signals`, local `execution_events`, và cuối cùng là exchange reconciliation trong `sync_exchange(...)` mới là chuỗi bằng chứng mạnh hơn để trả lời order đã được đặt/fill/cancel chưa. Tức là mức độ tin cậy tăng dần từ delivery ACK, lên local state, rồi tới nguồn thật là exchange.

**Câu chốt khi bảo vệ:** Muốn biết lệnh đã chạy thật chưa thì phải đi tới local recovery evidence và nguồn thật ở sàn, không dừng ở ACK nhận signal.

### Sơ đồ ERD 10 — Bản đồ định danh (ID topology) của Marcus

```mermaid
erDiagram
    USERS {
        string id PK
        string user_id UK
    }
    SUBSCRIPTIONS {
        string id PK
        string user_subscription_id UK
        string user_id
        string bot_id
    }
    BOTS {
        string id PK
        string bot_id UK
    }
    SIGNALS {
        string id PK
        string signal_id UK
        string bot_id
        text order_id
    }
    RAW_EVENTS {
        string event_id
        string bot_id
        string user_subscription_id
        string idempotency_key
        string correlation_id
        string source_conn_id
    }
    EXECUTION_EVENT {
        string event_id UK
        string signal_id
    }
    BOT_BACKTEST_RUNS {
        string run_id PK
        string bot_id
    }
    BOT_DRY_RUN_POSITIONS {
        string position_id
        string bot_id
        string source_signal_id
    }
    BOT_DRY_RUN_CLOSED_TRADES {
        string trade_id
        string bot_id
        string entry_signal_id
        string exit_signal_id
    }

    USERS ||--o{ SUBSCRIPTIONS : "user_id"
    BOTS ||--o{ SIGNALS : "bot_id"
    BOTS ||--o{ BOT_BACKTEST_RUNS : "bot_id"
    BOTS ||--o{ BOT_DRY_RUN_POSITIONS : "bot_id"
    BOTS ||--o{ BOT_DRY_RUN_CLOSED_TRADES : "bot_id"
    SUBSCRIPTIONS ||--o{ RAW_EVENTS : "user_subscription_id"
    SIGNALS ||--o{ EXECUTION_EVENT : "signal_id"
    SIGNALS ||--o{ BOT_DRY_RUN_POSITIONS : "source_signal_id"
    SIGNALS ||--o{ BOT_DRY_RUN_CLOSED_TRADES : "entry/exit signal_id"
```

Ghi chú: cùng một hàng dữ liệu thường có cả surrogate PK `id` và business key riêng. Khi bảo vệ phải nói rõ đang nối bằng khóa nào.

### ERD 59 — Vì sao nhiều bảng vừa có `id` vừa có business key như `signal_id`, `bot_id`, `user_id`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `signal_id` hay `bot_id` đủ ý nghĩa nghiệp vụ, tại sao nhiều bảng vẫn giữ thêm `id` kiểu surrogate key?

**Ví dụ như cho người 10 tuổi:** Một học sinh vừa có số báo danh nội bộ trong trường, vừa có mã căn cước dùng ra ngoài. Hai mã không vô dụng; chúng phục vụ hai kiểu quản lý khác nhau.

**Giải thích đúng kỹ thuật:** Nhiều entity JPA của backend dùng `id` làm PK kỹ thuật để ORM và persistence vận hành ổn định, trong khi business flow lại bám `user_id`, `bot_id`, `signal_id`, `user_subscription_id`, `run_id`. Riêng vài bảng như `bot_backtest_runs` chọn luôn `run_id` làm PK. Điều này phản ánh một hệ thống nghiêng về business-key contract nhưng vẫn chấp nhận surrogate PK ở nơi JPA/persistence tiện hơn. Khi vẽ ERD, nếu nhập nhằng giữa hai lớp khóa này, người nghe sẽ hiểu sai quan hệ join và scope identity.

**Câu chốt khi bảo vệ:** `id` là khóa kỹ thuật cho persistence, còn business key mới là khóa đi xuyên các contract và luồng nghiệp vụ.

### ERD 60 — `event_id`, `idempotency_key`, `correlation_id` và `source_conn_id` khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong `raw_events`, tại sao cần tới bốn kiểu định danh cho cùng một message?

**Ví dụ như cho người 10 tuổi:** Một bưu kiện có số vận đơn riêng, tem chống gửi trùng, mã nhóm chuyến đi chung, và mã cửa nhận hàng. Cả bốn đều dính tới cùng một kiện, nhưng trả lời bốn câu hỏi khác nhau.

**Giải thích đúng kỹ thuật:** `event_id` là định danh của event cụ thể. `idempotency_key` là khóa chống xử lý lặp, được unique theo `(bot_id, idempotency_key)`. `correlation_id` phục vụ truy vết nhiều bước cùng một câu chuyện nghiệp vụ hoặc debug chain. `source_conn_id` là session/đường vào đã phát sinh event, hữu ích cho routing hay điều tra kết nối. Bản thân `V5__raw_events_schema.sql` và `RawEventEntity` đều tách riêng index cho từng trường, cho thấy đây không phải trùng lặp tên gọi mà là bốn trục truy vấn độc lập.

**Câu chốt khi bảo vệ:** Trong log vận hành, một ID không đủ; mỗi ID đang đại diện cho một mục tiêu kiểm soát khác nhau.

### ERD 61 — Vì sao `order_id` không thể thay thế `signal_id` làm trục chính?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu cuối cùng mọi thứ đều đi tới lệnh trên sàn, tại sao không lấy `order_id` làm định danh chính của toàn flow?

**Ví dụ như cho người 10 tuổi:** Mã phiếu giao bài của cô giáo phải có trước khi em biết bài đó sau này được chấm bằng số trang nào trong tập vở. Không thể lấy mã trang cuối để thay luôn mã bài từ đầu.

**Giải thích đúng kỹ thuật:** `signal_id` xuất hiện từ SDK và tồn tại trước cả khi lệnh lên sàn. `order_id` chỉ có sau khi executor đã bắt đầu thực thi, thậm chí có thể thiếu hoặc chưa kịp persist lúc crash. Vì vậy hệ thống phải lấy `signal_id` làm xương sống trước, còn `order_id` là runtime enrichment để bắc sang exchange. Trong recovery, executor còn fallback bằng `clientOrderId = signal_id` chính vì `signal_id` mới là chìa khóa ổn định hơn trong nhiều failure mode.

**Câu chốt khi bảo vệ:** `signal_id` theo ý định giao dịch từ đầu đến cuối, còn `order_id` chỉ xuất hiện khi hệ thống đã chạm exchange.

### ERD 62 — `clientOrderId = signal_id` đang đóng vai trò gì trong mô hình?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao executor cố tình gắn `clientOrderId` theo `signal_id` thay vì phát sinh một mã hoàn toàn khác?

**Ví dụ như cho người 10 tuổi:** Em dán luôn mã bài tập của mình lên phong bì gửi đi. Nếu sau này mất biên nhận, người ta vẫn có thể tìm phong bì bằng chính mã bài đó.

**Giải thích đúng kỹ thuật:** Trong `execution.py`, khi không chắc local đã kịp lưu `order_id`, executor có thể quét open/closed orders và tìm theo `clientOrderId` khớp `signal_id`. Đây là cầu nối giữa identity ở tầng Marcus và identity tại exchange adapter. Nhờ vậy recovery không cần một bảng ánh xạ riêng quá sớm. Về mặt kiến trúc, đây là một quyết định rất thực dụng: dùng business key sẵn có để tăng khả năng tìm lại order sau crash hay network split.

**Câu chốt khi bảo vệ:** `clientOrderId = signal_id` là cây cầu recovery giữa signal contract và thế giới order trên sàn.

### ERD 63 — `position_id`, `trade_id`, `entry_signal_id`, `exit_signal_id` nói gì về causal lineage?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong dry-run/backtest analytics, các cột `position_id`, `trade_id`, `entry_signal_id`, `exit_signal_id`, `source_signal_id` đang giúp trả lời điều gì?

**Ví dụ như cho người 10 tuổi:** Một cuốn truyện không chỉ ghi kết quả cuối “bạn A thắng”, mà còn ghi bạn nào mở màn, lúc nào vào trận, lúc nào rời trận, để sau này kể lại câu chuyện đầy đủ.

**Giải thích đúng kỹ thuật:** `BotDryRunPositionEntity` có `position_id` và `source_signal_id`; `BotDryRunClosedTradeEntity` có `trade_id`, `entry_signal_id`, `exit_signal_id`; runtime sync còn tạo `trade_{entry}_{exit}` khi đủ hai signal. Nghĩa là analytics không chỉ lưu PnL tổng, mà còn giữ causal lineage: signal nào mở vị thế, signal nào đóng trade, nhiều event nào gom lại thành một trade. Đây là thứ rất quan trọng nếu hội đồng hỏi cách truy ngược từ trade analytics về quyết định phát signal ban đầu.

**Câu chốt khi bảo vệ:** Dry-run/backtest của Marcus có giữ dấu vết nhân quả giữa signal, position và trade, không chỉ giữ con số PnL cuối.

### ERD 64 — `run_id` khác `bot_id` ở đâu trong backtest persistence?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao backtest không chỉ gắn trực tiếp mọi thứ theo `bot_id`, mà còn cần `run_id` riêng?

**Ví dụ như cho người 10 tuổi:** Một bạn có thể thi nhiều đề khác nhau. Tên bạn là `bot_id`, còn từng lần đi thi cụ thể phải có số báo danh buổi thi riêng là `run_id`.

**Giải thích đúng kỹ thuật:** `bot_id` nói đây là chiến lược nào; `run_id` nói đây là lần chạy backtest nào của chiến lược đó. `bot_backtest_runs`, `bot_historical_portfolios` và `bot_historical_closed_trades` đều chứng minh điều này: cùng một bot có thể có nhiều run để so sánh cấu hình, giai đoạn dữ liệu hay benchmark khác nhau. Nếu chỉ bám `bot_id`, kết quả của các lần chạy sẽ ghi chồng, mất khả năng tái lập và so sánh.

**Câu chốt khi bảo vệ:** `bot_id` nhận diện chiến lược, còn `run_id` nhận diện một thí nghiệm cụ thể của chiến lược đó.

### ERD 65 — Vì sao `trade_id` của dry-run và `trade_id` của historical không nên được hiểu là cùng không gian khóa?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cùng tên `trade_id` ở dry-run và historical có nghĩa là có thể join thẳng chúng như cùng một namespace không?

**Ví dụ như cho người 10 tuổi:** Hai trường khác nhau đều có học sinh số 15, nhưng số 15 ở trường A không phải mặc định là cùng người với số 15 ở trường B.

**Giải thích đúng kỹ thuật:** `bot_dry_run_closed_trades` unique theo `(bot_id, trade_id)`, còn `bot_historical_closed_trades` unique theo `(run_id, trade_id)`. Chúng sống trong hai bối cảnh khác nhau: một bên là runtime/out-of-sample hoặc dry-run operational path, một bên là backtest run-specific historical path. Cùng tên trường không đồng nghĩa cùng miền định danh. Khi nói trước hội đồng, nên gọi đây là “same label, different scope” để tránh bị hiểu nhầm thành một global trade registry.

**Câu chốt khi bảo vệ:** Tên cột giống nhau chưa đủ kết luận cùng không gian khóa; scope mới là điều quyết định.

### Sơ đồ ERD 11 — Mỗi câu hỏi vận hành nên đọc bảng nào trước

```mermaid
flowchart TD
    Q1["Lệnh đã được executor nhận chưa?"] --> A1["signals.status / signal_ack"]
    Q2["Lệnh đã chạy thật trên runtime chưa?"] --> A2["execution_signals + execution_events local"]
    Q3["Lệnh đã được backend event-sync chấp nhận chưa?"] --> A3["execution_event + execution_state"]
    Q4["Executor còn online không?"] --> A4["Redis TTL online marker + heartbeat raw_events"]
    Q5["Trader nào sở hữu log này?"] --> A5["raw_events.user_subscription_id"]
    Q6["Current equity của user là bao nhiêu?"] --> A6["user_portfolios.total_capital"]
    Q7["Equity series trên chart lấy từ đâu?"] --> A7["portfolio_aggregate_history + tail từ user_portfolios"]
    Q8["Signal detail của bot đang hiển thị gì?"] --> A8["signals / signal_id"]
```

Ghi chú: sơ đồ này là source-of-truth map cho read path, không phải ERD quan hệ thuần túy.

### ERD 66 — `user_portfolios` và `portfolio_aggregate_history` có thể bất đồng theo cách nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu chart và current equity nhìn lệch nhau một nhịp, điều đó có mâu thuẫn logic không?

**Ví dụ như cho người 10 tuổi:** Bảng điểm treo tường chụp lại tình hình lúc sáng, còn sổ giáo viên trên bàn vừa được cập nhật thêm điểm mới chiều nay. Hai chỗ lệch nhau một nhịp không có nghĩa một bên chắc chắn sai.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter.listDashboardEquitySeries(...)` lấy chuỗi từ `portfolio_aggregate_history`, nhưng phần đuôi hiện tại lại gắn thêm `currentPortfolioState(userId).totalCapital` từ `user_portfolios`. Do đó, history tail và current aggregate có thể khác nhau trong cửa sổ ghi/đồng bộ. Đây là thiết kế read path cố ý để chart luôn có điểm current, chứ không phải bug mặc định. Khi phân tích sự cố chart spike, phải kiểm tra cả hai bảng thay vì chỉ nhìn một bên.

**Câu chốt khi bảo vệ:** History series và current aggregate là hai projection gần nhau nhưng không bắt buộc ghi cùng một thời điểm.

### ERD 67 — Nếu hỏi “current equity của user là bao nhiêu?”, bảng nào đáng tin trước?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong backend hiện tại, nếu cần trả lời nhanh current equity của user, nên đọc từ đâu?

**Ví dụ như cho người 10 tuổi:** Muốn biết hiện ví còn bao nhiêu tiền, em nhìn số tổng mới nhất trong ví, không cộng lại từ cả quyển sổ chi tiêu lịch sử mỗi lần cần trả lời.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter.currentPortfolioState(userId)` đọc `user_portfolios` và dùng `totalCapital` làm current aggregate. Ngay cả `listDashboardEquitySeries(...)` cũng lấy tail current từ đó. Vì vậy nếu hỏi current equity ở thời điểm “bây giờ”, `user_portfolios` là projection đầu tiên đáng xem. Còn `portfolio_aggregate_history` phù hợp hơn cho chuỗi thời gian hoặc điều tra xem giá trị đã diễn tiến thế nào.

**Câu chốt khi bảo vệ:** Muốn current equity thì nhìn `user_portfolios`; muốn lịch sử equity thì nhìn `portfolio_aggregate_history`.

### ERD 68 — `signals` hay `raw_events` mới là chỗ đúng để trả signal detail ra dashboard?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi UI cần hiển thị danh sách signal, tại sao không lấy trực tiếp từ `raw_events` cho “đầy đủ log” hơn?

**Ví dụ như cho người 10 tuổi:** Nếu em muốn biết bài tập chính thức nào đã được giao, em xem sổ đầu bài. Nếu muốn xem cả tin nhắn nháp, cuộc gọi và giấy nháp, em mới lục hộp thư và sổ liên lạc.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter.listSignals...` đọc `SignalEntity` từ `signals` làm nguồn chính cho signal list/detail. `raw_events` chỉ được dùng thêm như lớp bổ trợ khi `buildRawPayload(signal)` thử đọc payload theo event ID. Điều này cho thấy signal detail theo góc nhìn sản phẩm đang bám bản ghi nghiệp vụ đã được chuẩn hóa, chứ không bám log thô. `raw_events` rất giàu context nhưng không phải bảng chính để kể “đây là signal nào của bot”.

**Câu chốt khi bảo vệ:** Dashboard signal list nên lấy từ `signals`; `raw_events` chỉ là bằng chứng audit bổ sung khi cần đào sâu.

### ERD 69 — Alias `signal_id`/`signalId` có phải là schema duplication không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi SDK và executor chấp nhận cả `signal_id` lẫn `signalId`, có phải hệ thống đang bị rối contract không?

**Ví dụ như cho người 10 tuổi:** Một cô giáo chấp nhận em viết “Lớp 10A” hoặc “lop_10A” trên phiếu cũ để giúp chuyển tiếp, nhưng trong sổ chính thức cô vẫn chuẩn hóa về một cách ghi duy nhất.

**Giải thích đúng kỹ thuật:** `quant_signal_sdk.client._prepare_signal_payload()` chuẩn hóa đầu vào sang `signalId`, `botId`, `generatedTimestamp`; `ws_client` và nhiều handler local vẫn đọc được snake_case để tương thích transport/runtime cũ. Đây là compatibility layer ở rìa hệ thống, không phải lời mời để database persist hai cột khác nhau hay contract lõi mơ hồ. Khi bảo vệ, nên nói rõ: aliasing được cho phép ở biên để tương thích, còn canonical transport và persistence vẫn đi về một tên chính.

**Câu chốt khi bảo vệ:** Alias ở biên là để chuyển tiếp an toàn, không phải dấu hiệu schema lõi bị nhân đôi.

### ERD 70 — `ExecutionEventType` enum name và backend wire code khác nhau có ý nghĩa gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao local transport vừa có `ORDER_PLACED`, `POSITION_CLOSED`, vừa map sang wire code kiểu `order.placed`, `position.closed`?

**Ví dụ như cho người 10 tuổi:** Trong lớp em có thể gọi bạn là “Bạn Minh”, còn trên sổ điểm nhà trường ghi theo mã chuẩn như “HS.MINH.01”. Hai cách gọi khác nhau nhưng chỉ về cùng một người.

**Giải thích đúng kỹ thuật:** `execution_event_transport.py` định nghĩa enum nội bộ `ExecutionEventType` dạng UPPER_SNAKE để code local dễ thao tác, nhưng `_BACKEND_EVENT_TYPE_CODES` map chúng sang wire code canonical như `signal.accepted`, `order.filled`, `position.closed`. `parse_execution_event_type(...)` còn chấp nhận cả hai chiều để tương thích. Điều này cho thấy contract event đã tách khá rõ giữa representation nội bộ và representation trên dây. Nó không phải duplication vô nghĩa; nó là adapter layer giữa domain enum và wire protocol.

**Câu chốt khi bảo vệ:** Enum nội bộ và wire code khác tên nhưng cùng semantics; adapter layer đang làm nhiệm vụ chuẩn hóa giữa code và protocol.

### Sơ đồ ERD 12 — Một `signal_id` đi qua ba lớp trạng thái khác nhau

```mermaid
flowchart LR
  A["signals\nstatus: RECEIVED / ACKNOWLEDGED / FAILED"] -->|"cùng signal_id"| B["backend execution_state\nsignal_state / order_state / position_state\nlast_sequence"]
  A -->|"frame signal qua WebSocket"| C["local execution_signals\nsignal_state / order_state / position_state\nexecution_phase"]
  C --> D["execution_events\nlog cục bộ bất biến"]
  D --> E["outbound_execution_events\nhàng chờ gửi event lên backend"]
  E -->|"execution_event + execution_ack"| B
```

### Sơ đồ ERD 13 — Hai outbox cục bộ và hai loại ACK không cùng nghĩa

```mermaid
flowchart TD
  A["backend gửi frame signal"] --> B["local persist_received_signal(...)"]
  B --> C["gửi signal_ack"]
  D["exchange xác nhận order / fill"] --> E["confirm_execution_and_queue_events(...)"]
  E --> F["execution_events\nnhật ký bất biến"]
  E --> G["outbound_execution_events\nchờ backend ACK"]
  G --> H["backend execution_ack = OK / OUT_OF_ORDER / ERROR"]
  H -->|OK| I["xóa row khỏi outbox"]
  H -->|OUT_OF_ORDER| J["requeue từ execution_events theo sequence"]
  K["nhánh replay / event-sync inbound"] --> L["execution_acks\nACK outbox riêng"]
```

### ERD 71 — Tại sao một `signal_id` lại có tới ba lớp trạng thái?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao cùng một `signal_id` lại xuất hiện ở `signals`, backend `execution_state`, và local `execution_signals`?

**Ví dụ như cho người 10 tuổi:** Một bưu kiện có thể đồng thời có ba sổ: sổ bưu điện ghi “đã nhận kiện”, sổ kho ghi “đang đóng gói hay đã giao”, còn sổ tài xế ghi chính xác xe của mình đang chở tới đâu. Cùng một kiện, nhưng mỗi sổ trả lời một câu hỏi khác.

**Giải thích đúng kỹ thuật:** `signals.status` ở backend hiện chủ yếu nói về vòng đời giao signal ở mức delivery như `RECEIVED` và `ACKNOWLEDGED`. Backend `execution_state` lại là projection của event-sync để theo dõi `signal_state`, `order_state`, `position_state`, `last_sequence`. Còn local `execution_signals` trong SQLite là trạng thái runtime và recovery trên chính máy executor. Đây không phải ba bản sao vô nghĩa; đây là ba lớp quan sát phục vụ ba mục đích: ingest/delivery, platform-side sync, và device-local execution truth.

**Câu chốt khi bảo vệ:** Cùng `signal_id`, nhưng mỗi lớp trạng thái trả lời một câu hỏi khác nhau nên không thể gộp cơ học.

### ERD 72 — `signal_ack` có phải là bằng chứng đặt lệnh thành công không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend đã nhận `signal_ack`, có thể kết luận local executor đã đặt lệnh lên sàn thành công chưa?

**Ví dụ như cho người 10 tuổi:** Em báo với cô rằng em đã nhận đề bài vào cặp sách. Điều đó chỉ chứng minh em đã cầm đề, chưa chứng minh em đã làm xong bài hay nộp đúng đáp án.

**Giải thích đúng kỹ thuật:** `ws_client.py` chỉ gửi `signal_ack` sau khi handler đã persist signal durable; comment trong code còn ghi rõ “Acknowledge only after the handler durably persists the signal”. `engine.py` cũng tách riêng bước `_persist_received_signal(...)` trước khi ACK. Vì vậy `signal_ack` chỉ là bằng chứng local đã nhận và ghi bền vững frame signal. Đặt lệnh, fill, fail, protection hay recovery đều nằm ở luồng thực thi phía sau, được phản ánh qua `execution_events`, `outbound_execution_events`, local state, và cuối cùng là exchange reconciliation.

**Câu chốt khi bảo vệ:** `signal_ack` chứng minh nhận signal an toàn, không chứng minh order đã được đặt hay fill.

### ERD 73 — `execution_events` và `outbound_execution_events` khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao local SQLite cần cả `execution_events` lẫn `outbound_execution_events` thay vì chỉ một bảng?

**Ví dụ như cho người 10 tuổi:** Một quyển là nhật ký đã xảy ra thật, không được xóa; quyển còn lại là khay thư những lá thư em còn phải gửi đi. Có thư đã ghi vào nhật ký rồi nhưng vẫn đang nằm trong khay chờ bưu tá lấy.

**Giải thích đúng kỹ thuật:** `execution_events` là append-only log của các event thực thi đã được local xác nhận và lưu như bằng chứng lịch sử. `outbound_execution_events` lại là outbox tạm thời chứa những event còn phải gửi hoặc gửi lại cho backend cho tới khi nhận `execution_ack` thành công. Khi backend báo `OUT_OF_ORDER`, local không viết lại lịch sử; nó đọc lại `execution_events` và tái tạo `outbound_execution_events` từ sequence bị thiếu. Vì vậy một bảng giữ sự thật lịch sử, bảng kia giữ trách nhiệm vận chuyển.

**Câu chốt khi bảo vệ:** `execution_events` là log bất biến; `outbound_execution_events` là hàng chờ giao hàng, có thể xóa hoặc dựng lại.

### ERD 74 — `execution_acks` dùng khi nào, và vì sao không gộp với outbox event?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `outbound_execution_events`, vì sao local còn giữ thêm bảng `execution_acks`?

**Ví dụ như cho người 10 tuổi:** Một hộp là thư em gửi đi kể chuyện của mình; hộp kia là giấy báo “em đã nhận được thư của cô”. Hai loại giấy này đi ngược chiều nhau nên không thể trộn thành một đống nếu muốn quản lý gọn.

**Giải thích đúng kỹ thuật:** `execution_acks` là ACK outbox cục bộ cho nhánh inbound `execution_event` hoặc replay/event-sync, tức local cần gửi phản hồi đã nhận hay báo lỗi cho event do backend phát xuống. `outbound_execution_events` lại là business events do local phát ra sau khi runtime/exchange đã xác nhận trạng thái mới. Hai bảng có chiều dữ liệu, retry semantics và ý nghĩa nghiệp vụ khác nhau. Nếu gộp chúng, hệ thống sẽ lẫn giữa “tôi đang kể điều gì đã xảy ra” và “tôi xác nhận đã nhận event của anh”.

**Câu chốt khi bảo vệ:** `execution_acks` là outbox cho ACK; `outbound_execution_events` là outbox cho business event — cùng là hàng chờ nhưng khác hướng và khác nghĩa.

### ERD 75 — `confirm_execution_and_queue_events(...)` đang bảo vệ invariant gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao local không update state trước rồi hẵng append event lên outbox sau?

**Ví dụ như cho người 10 tuổi:** Nếu cô vừa sửa điểm trong sổ nhưng quên phát thông báo cho phụ huynh, mọi người sẽ thấy thông tin lệch nhau. Tốt nhất là sửa sổ và bỏ thư báo vào khay trong cùng một lần làm việc.

**Giải thích đúng kỹ thuật:** `LocalExecutionStore.confirm_execution_and_queue_events(...)` mở transaction, update `execution_signals`, rồi `INSERT OR IGNORE` vào `execution_events` và `outbound_execution_events` trước khi commit. Invariant mà đoạn này giữ là: một trạng thái exchange đã được local công nhận thì phải có log event tương ứng và phải có khả năng vận chuyển trạng thái đó lên backend. Nó ngăn hai kiểu lệch nguy hiểm: state đã đổi nhưng không có event để audit/gửi lại, hoặc outbox đã có event nhưng local state chưa phản ánh kết quả thực thi.

**Câu chốt khi bảo vệ:** Local commit state và queue event theo kiểu một giao dịch để tránh “đổi trạng thái mà quên phát tin”.

### ERD 76 — Backend trả `OUT_OF_ORDER` thì local sửa bằng cách nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend báo sequence sai thứ tự, local có rewrite lịch sử không?

**Ví dụ như cho người 10 tuổi:** Nếu cô nói em đang kể thiếu trang 5, em không xé sổ cũ đi viết lại; em mở đúng từ trang 5 rồi gửi lại phần còn thiếu theo thứ tự.

**Giải thích đúng kỹ thuật:** Trong `_handle_execution_ack(...)`, nếu backend trả `errorCode = OUT_OF_ORDER`, local parse `expected_sequence` từ error message rồi gọi `requeue_outbound_execution_events(signal_id, expected_sequence)`. Hàm này không sửa `execution_events`; nó đọc lại immutable log theo `signal_id` và dựng lại các row bị thiếu trong `outbound_execution_events`. Sau đó local flush lại queue. Nghĩa là chiến lược khôi phục dựa trên replay từ log cục bộ, không phải chỉnh tay state hiện tại hay viết lại lịch sử đã lưu.

**Câu chốt khi bảo vệ:** `OUT_OF_ORDER` được chữa bằng replay từ log cục bộ, không phải bằng sửa lịch sử đã xảy ra.

### ERD 77 — `protection_status`, `tp_order_id`, `sl_order_id` hiện sống ở đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi nói về take-profit/stop-loss thật trên sàn, những trường như `tp_order_id`, `sl_order_id`, `protection_status` nằm ở lớp nào của hệ thống?

**Ví dụ như cho người 10 tuổi:** Tờ giao bài chỉ ghi “nếu điểm thấp thì gọi phụ huynh”; còn số điện thoại cụ thể của bố mẹ và việc đã gọi chưa lại nằm trong sổ theo dõi của cô chủ nhiệm tại lớp.

**Giải thích đúng kỹ thuật:** `signals` backend có các trường input như `stop_loss` và `take_profit`, tức ý định bảo vệ đi kèm signal. Nhưng ID lệnh TP/SL thực tế, trạng thái `PROTECTED`, `PARTIALLY_PROTECTED` hay `UNPROTECTED` được tạo ra trong `execution.py` sau khi local thật sự đặt protection order trên sàn, rồi persist vào `execution_signals` qua `confirm_execution_and_queue_events(...)`. Vì vậy, nếu hội đồng hỏi “đã đặt TP/SL thật chưa”, nguồn sát thực tế hơn là local runtime và exchange, không chỉ là record signal ban đầu trên platform.

**Câu chốt khi bảo vệ:** Ý định TP/SL nằm trong signal; ID lệnh bảo vệ và protection status là trạng thái thực thi cục bộ sau khi chạm sàn.

### ERD 78 — Invariant nào nằm ở database, invariant nào nằm ở state engine?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Hệ thống chống sai lệch chỉ bằng unique index trong DB hay còn lớp kiểm tra nào khác?

**Ví dụ như cho người 10 tuổi:** Ổ khóa cửa giúp không cho hai người mở cùng một ngăn, nhưng vẫn cần nội quy lớp để biết ai được vào trước, ai không được vào sau khi cửa đã đóng.

**Giải thích đúng kỹ thuật:** SQLite giữ các invariant cấu trúc như `execution_signals.signal_id` unique, `execution_events.event_id` unique và `UNIQUE (signal_id, sequence)`. Nhưng invariant ngữ nghĩa nằm ở `ExecutionStateEngine`: không cho event tới sau khi position đã `CLOSED`, bắt buộc sequence đúng nhịp, và chỉ chấp nhận transition hợp lệ giữa `order_state` hay `position_state`. Backend `SyncExecutionEventUseCase` cũng lặp lại lớp bảo vệ sequence/transition của riêng nó. Redis online status chỉ là tín hiệu liveness, không phải nơi quyết định event ordering hay execution truth.

**Câu chốt khi bảo vệ:** DB chặn trùng về hình thức; state engine chặn sai về nghĩa.

### ERD 79 — `signals.status = ACKNOWLEDGED` nhưng local đã `OPEN` có mâu thuẫn không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend mới chỉ hiện `ACKNOWLEDGED` còn local executor đã lưu `signal_state = OPEN`, có phải hệ thống đang bất nhất?

**Ví dụ như cho người 10 tuổi:** Bưu điện chỉ biết tài xế đã nhận gói hàng, còn cuốn sổ của tài xế biết rằng gói đó đã lên xe và đang đi giao. Hai góc nhìn khác nhau, không phải hai người nói ngược nhau.

**Giải thích đúng kỹ thuật:** `signals.status = ACKNOWLEDGED` chỉ trả lời rằng signal đã được local nhận bền vững qua WebSocket. Local `execution_signals.signal_state = OPEN` lại cho biết runtime trên máy executor đã đi xa hơn, ví dụ đã xác nhận order được đặt hoặc position đã mở. Backend execution-state có thể dần bắt kịp qua `execution_event`/`execution_ack`, nhưng delivery status và execution progress vốn không đồng hồ hóa vào cùng một field. Vì vậy khác nhau về giá trị không đồng nghĩa với mâu thuẫn; nó chỉ phản ánh độ sâu quan sát khác nhau.

**Câu chốt khi bảo vệ:** `ACKNOWLEDGED` là nhìn từ delivery; `OPEN` là nhìn từ execution runtime — khác lớp nên khác giá trị là bình thường.

### ERD 80 — Khi điều tra ca “sàn đã khớp nhưng dashboard chưa thấy”, nên lần theo thứ tự nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu cần audit một ca thực chiến mà sàn có vẻ đã nhận lệnh nhưng dashboard hoặc backend chưa phản ánh đúng, nên đọc những bảng hay module nào trước?

**Ví dụ như cho người 10 tuổi:** Khi tìm một món đồ thất lạc, em xem nơi chắc chắn nhất trước, rồi mới lần ngược ra các nơi ghi chép và bảng thông báo.

**Giải thích đúng kỹ thuật:** Thứ tự hợp lý là: kiểm tra exchange hoặc logic `sync_exchange(...)` để xác nhận sự kiện thật; xem local `execution_signals` và `execution_events` để biết máy executor đã tin điều gì; xem `outbound_execution_events` còn pending hay đã bị requeue; sau đó mới nhìn backend `execution_state` và các projection dashboard như `signals`, `user_portfolios`, `portfolio_aggregate_history`. Cách này bám đúng nguyên tắc nguồn sự thật gần runtime trước, projection sản phẩm sau. Nếu đảo ngược thứ tự, rất dễ kết luận sai chỉ vì dashboard đang trễ đồng bộ.

**Câu chốt khi bảo vệ:** Điều tra từ exchange và local log ra ngoài; đừng bắt đầu từ dashboard rồi suy ngược vào runtime.

### Sơ đồ ERD 14 — Ownership của trader, kênh giao hàng và dấu hiệu online là ba lớp khác nhau

```mermaid
flowchart LR
  A["subscriptions\nuser_subscription_id\nuser_id\nbot_id\nws_token\nexecutor_connected"] -->|"ws_token"| B["ExecutorSessionRegistry\nsessionByWsToken\nwsTokensByBotId\nsubscriptionIdByWsToken"]
  A -->|"ws_token"| C["Redis key\nmarcus:executor:online:{wsToken}\nTTL rolling"]
  A -->|"user_subscription_id"| D["raw_events\nuser_subscription_id\nsource_conn_id\nsequence_no"]
  A -->|"user_subscription_id"| E["portfolio_accounts\nunique(user_subscription_id)"]
  B -->|"broadcastToBot(botId)"| F["WebSocketSession"]
```

### Sơ đồ ERD 15 — Current equity của user là projection, không phải tổng ngẫu hứng từ mọi bảng lịch sử

```mermaid
flowchart TD
  A["subscriptions\nuser_subscription_id"] --> B["portfolio_accounts\n1 row / subscription"]
  B -->|"fresh active rows"| C["JpaPortfolioSyncAdapter.syncBalance(...)"]
  C --> D["user_portfolios\n1 row / user\ncurrent aggregate"]
  C --> E["portfolio_balance_history\nsnapshot từng account"]
  C --> F["portfolio_aggregate_history\nsnapshot tổng hợp theo user"]
```

### Sơ đồ ERD 16 — Ba data plane khác nhau: backtest, dry-run và leaderboard/telemetry

```mermaid
flowchart LR
  A["bot_backtest_runs\nrun_id"] --> B["bot_historical_portfolios\nrun_id,timestamp"]
  A --> C["bot_historical_closed_trades\nrun_id,trade_id"]
  D["bot_dry_run_positions\nbot_id,position_id"] --> E["bot_dry_run_closed_trades\nbot_id,trade_id"]
  F["bot_telemetry_points\nbot_id,timestamp"] --> G["bot_leaderboard_metrics\n(bot_id,data_source)"]
  B --> G
  D --> G
```

### ERD 81 — Tại sao `ExecutorSessionRegistry` vừa “một wsToken một session” nhưng vẫn broadcast cho nhiều người?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu policy là một `wsToken` chỉ được giữ một session, tại sao `broadcastToBot(botId)` vẫn có thể fan-out tới nhiều executor?

**Ví dụ như cho người 10 tuổi:** Mỗi vé vào cửa chỉ cho một người cầm, nhưng một buổi chiếu phim có thể có rất nhiều khán giả. Một vé không được nhân đôi, nhưng nhiều vé khác nhau vẫn cùng xem một màn hình.

**Giải thích đúng kỹ thuật:** `ExecutorSessionRegistry` giữ invariant “single-session-per-wsToken”: kết nối mới với cùng `wsToken` sẽ đẩy kết nối cũ ra ngoài. Nhưng cùng một `botId` có thể có nhiều subscriber, nên registry còn giữ secondary index `wsTokensByBotId` để broadcast một frame signal tới mọi `wsToken` đang active cho bot đó. Vì vậy cardinality đúng là: một subscription một `wsToken`, một `wsToken` một session active, nhưng một `botId` có thể ánh xạ sang nhiều `wsToken`. Đây là cách backend tách ownership khỏi fan-out.

**Câu chốt khi bảo vệ:** Single-session áp cho từng `wsToken`; fan-out áp cho tập `wsToken` cùng subscribe vào một `botId`.

### ERD 82 — Redis online key có thay thế được `ExecutorSessionRegistry` không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `marcus:executor:online:{wsToken}` trong Redis, backend có thể bỏ hẳn session registry trong memory không?

**Ví dụ như cho người 10 tuổi:** Đèn trước cửa cho biết trong nhà có người, nhưng không cho em biết người đó đang ngồi ghế nào để đưa tận tay một tờ giấy.

**Giải thích đúng kỹ thuật:** `RedisExecutorOnlineStatusAdapter` chỉ lưu dấu hiệu liveness theo TTL, tức biết `wsToken` nào còn “có nhịp tim”. Nó không giữ `WebSocketSession` object, không có map `botId -> sessions`, và không thể tự gửi frame signal. `ExecutorSessionRegistry` mới là nơi giữ connection handle thật để `broadcastToBot(...)` gửi message. Redis key hết hạn thì useful cho health/status, nhưng nó không thay được registry in-memory ở lớp delivery. Nói ngắn: Redis trả lời “còn sống không”, registry trả lời “gửi cho socket nào”.

**Câu chốt khi bảo vệ:** Redis TTL là tín hiệu online; session registry mới là địa chỉ gửi frame thật.

### ERD 83 — Vì sao `raw_events` phải thêm `user_subscription_id` thay vì chỉ lưu `bot_id`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu mọi event executor đều gắn với một bot, sao còn phải scope `raw_events` theo `user_subscription_id`?

**Ví dụ như cho người 10 tuổi:** Nhiều bạn có thể cùng học một lớp Toán, nhưng mỗi bài làm vẫn phải ghi tên học sinh cụ thể. Nếu chỉ ghi “lớp Toán” thì không biết bài đó của ai.

**Giải thích đúng kỹ thuật:** Migration `V21__scope_raw_executor_events_to_subscription.sql` thêm cột `user_subscription_id` và index `(user_subscription_id, received_at)` vì nhiều trader có thể cùng chạy executor cho cùng một `botId`. `RawEventEntity` cũng ghi rõ ownership này. Nếu chỉ lưu `bot_id`, operator có thể audit tổng thể nhưng UI hoặc điều tra theo trader sẽ dễ lẫn event của các subscription khác nhau. `user_subscription_id` biến log thô từ “bot-level stream” thành “subscription-owned stream”, rất quan trọng khi một bot có nhiều người theo dõi đồng thời.

**Câu chốt khi bảo vệ:** `bot_id` nói event thuộc chiến lược nào; `user_subscription_id` nói nó thuộc trader nào.

### ERD 84 — Tại sao `portfolio_accounts` khóa theo `user_subscription_id` chứ không khóa theo `ws_token`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `ws_token` là định danh executor khi kết nối, tại sao bảng `portfolio_accounts` lại unique theo `user_subscription_id`?

**Ví dụ như cho người 10 tuổi:** Số thẻ thành viên cho biết em là ai trong câu lạc bộ, còn bộ đàm chỉ là kênh liên lạc tạm thời để cô gọi em lúc đang trực. Thay bộ đàm không có nghĩa em trở thành người khác.

**Giải thích đúng kỹ thuật:** `subscriptions` mang cả `user_subscription_id` lẫn `ws_token`, nhưng hai thứ này có vai trò khác nhau. `ws_token` là credential/transport key dùng cho handshake và registry session; `user_subscription_id` là khóa ownership ổn định để nối DB như `portfolio_accounts` và `raw_events`. `PortfolioAccountEntity` unique theo `user_subscription_id`, còn `ws_token` chỉ là một thuộc tính đi kèm để truy dấu luồng kết nối. Nếu dùng `ws_token` làm khóa quan hệ chính, ta sẽ trộn identity bền vững với transport credential có thể bị rotate hoặc supersede bởi session khác.

**Câu chốt khi bảo vệ:** `user_subscription_id` là khóa ownership; `ws_token` là khóa giao vận.

### ERD 85 — Muốn trả lời “current equity bây giờ là bao nhiêu?” thì nên đọc bảng nào trước?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong cụm portfolio hiện tại, đâu là projection đúng để trả lời current equity của user tại thời điểm hiện tại?

**Ví dụ như cho người 10 tuổi:** Muốn biết ví bây giờ còn bao nhiêu tiền, em nhìn con số tổng đang ghi ngoài ví, không cộng lại từ tất cả hóa đơn cũ trước khi trả lời.

**Giải thích đúng kỹ thuật:** `JpaPortfolioSyncAdapter.syncBalance(...)` upsert từng `portfolio_accounts`, sau đó lọc các account còn fresh/active, cộng chúng lại và ghi projection hiện tại vào `user_portfolios`. Vì vậy `user_portfolios.total_capital` là current aggregate một user nên đọc đầu tiên. `portfolio_balance_history` và `portfolio_aggregate_history` dùng cho chuỗi thời gian và forensic, không phải projection nhanh nhất cho câu hỏi “ngay lúc này bao nhiêu”. Nếu hội đồng hỏi vì sao dashboard nên đọc `user_portfolios`, câu trả lời là vì đó là bản tổng hợp current-state đã được adapter chuẩn hóa.

**Câu chốt khi bảo vệ:** Cần current equity thì đọc `user_portfolios`; lịch sử chỉ là bằng chứng bổ trợ.

### ERD 86 — `portfolio_balance_history` khác `portfolio_aggregate_history` ở cấp hạt dữ liệu nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Hai bảng lịch sử portfolio này khác nhau ở điểm nào, và khi nào nên dùng bảng nào?

**Ví dụ như cho người 10 tuổi:** Một quyển ghi số tiền của từng hũ riêng lẻ mỗi ngày; quyển kia ghi tổng cộng của tất cả các hũ sau khi cộng xong. Nhìn tên đều là “lịch sử tiền” nhưng mức hạt khác nhau.

**Giải thích đúng kỹ thuật:** `portfolio_balance_history` là snapshot theo từng subscription/account, nên nó giữ `user_subscription_id`, `bot_id`, `execution_mode`, `exchange_id`, `currency`, và các số dư riêng cho account đó tại `snapshot_at`. `portfolio_aggregate_history` lại là snapshot đã cộng ở cấp user, có `fresh_accounts_count`, `stale_accounts_count`, `data_freshness`, và không còn gắn với một subscription cụ thể. Vì vậy điều tra “account nào kéo sai số” thì vào balance history; còn vẽ equity curve cấp user hoặc audit aggregate freshness thì vào aggregate history.

**Câu chốt khi bảo vệ:** `balance_history` là lịch sử từng account; `aggregate_history` là lịch sử tổng hợp theo user.

### ERD 87 — `data_freshness`, `fresh_accounts_count`, `stale_accounts_count` đang bảo vệ điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `user_portfolios` và `portfolio_aggregate_history` phải lưu thêm freshness metadata thay vì chỉ lưu tổng tiền?

**Ví dụ như cho người 10 tuổi:** Nếu em cộng điểm của ba bạn mà một bạn nghỉ học cả tuần chưa nộp điểm mới, cô phải ghi chú rằng tổng này chỉ “tạm ổn” chứ chưa thật sự đầy đủ.

**Giải thích đúng kỹ thuật:** `JpaPortfolioSyncAdapter` chỉ cộng các `portfolio_accounts` còn active và có `last_sync_at` chưa quá ngưỡng 24 giờ. Từ đó nó suy ra `freshAccountsCount`, `staleAccountsCount`, và `dataFreshness = FRESH | PARTIAL | STALE`. Metadata này bảo vệ UI khỏi việc coi một aggregate có vẻ hợp lệ là hoàn toàn đáng tin, trong khi thực ra một số account đã cũ. Nó cũng giúp chẩn đoán ca contamination khi nhiều account cùng user đang active nhưng không cùng execution mode hoặc không cùng freshness.

**Câu chốt khi bảo vệ:** Không chỉ cần con số tổng; còn phải biết con số đó được cộng từ bao nhiêu account còn tươi.

### ERD 88 — `bot_backtest_runs`, `bot_historical_portfolios`, `bot_historical_closed_trades` đang tạo thành quan hệ gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong dữ liệu backtest, `run_id` có vai trò gì và vì sao cần tách run khỏi points/trades?

**Ví dụ như cho người 10 tuổi:** Một lần thi là một “đợt thi” có mã riêng; trong đợt đó sẽ có bảng điểm từng buổi và danh sách từng bài làm. Nếu không có mã đợt thi, em sẽ trộn lẫn kết quả của nhiều lần thi khác nhau.

**Giải thích đúng kỹ thuật:** `bot_backtest_runs` giữ metadata của một lần chạy như `run_id`, `bot_id`, `run_name`, `started_at`, `ended_at`, `metrics_json`. `bot_historical_portfolios` và `bot_historical_closed_trades` dùng `run_id` để gắn toàn bộ equity points và closed trades vào đúng lần chạy đó; chúng còn có unique index `(run_id, timestamp)` và `(run_id, trade_id)` để tránh trùng trong cùng run. `JpaBotBacktestAdapter.saveRun(...)` lưu run trước rồi save toàn bộ points/trades theo run tương ứng. Đây là mô hình batch snapshot, không phải stream live.

**Câu chốt khi bảo vệ:** `run_id` là “vỏ hồ sơ” của backtest; points và trades là nội dung nằm bên trong hồ sơ đó.

### ERD 89 — Dữ liệu dry-run nối từ signal sang position rồi closed trade như thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi “một lệnh paper-trading này bắt nguồn từ signal nào”, hệ thống có lineage đến mức nào?

**Ví dụ như cho người 10 tuổi:** Một chiếc xe đồ chơi đang chạy có nhãn ghi nó được bật bởi nút nào; khi xe dừng lại, biên bản kết thúc còn ghi cả nút mở máy lẫn nút tắt máy.

**Giải thích đúng kỹ thuật:** Ở SDK, `DryRunStateTracker` tạo `position_id` theo `market_type:symbol`, gắn `source_signal_id` cho position đang mở, và khi đóng lệnh sẽ tạo `trade_id` ưu tiên dạng `trade_{entry_signal}_{exit_signal}`. Phía backend, `bot_dry_run_positions` giữ `source_signal_id`, còn `bot_dry_run_closed_trades` giữ `entry_signal_id` và `exit_signal_id`. `JpaBotDryRunAdapter.syncSnapshot(...)` upsert các bản ghi này theo `bot_id + position_id` hoặc `bot_id + trade_id`. Vì vậy dry-run hiện có lineage khá tốt từ signal mở đến signal đóng, dù không phải mô hình portfolio kế toán đầy đủ.

**Câu chốt khi bảo vệ:** Dry-run không chỉ có PnL tổng; nó còn giữ được dấu vết signal mở và signal đóng của từng trade.

### ERD 90 — `bot_telemetry_points` và `bot_leaderboard_metrics` khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có telemetry theo thời gian, tại sao còn phải materialize thêm `bot_leaderboard_metrics`?

**Ví dụ như cho người 10 tuổi:** Một quyển vở ghi điểm từng ngày giúp em xem lại hành trình học tập; còn bảng xếp hạng cuối tháng là con số đã tính sẵn để so nhanh giữa các bạn.

**Giải thích đúng kỹ thuật:** `bot_telemetry_points` là time-series theo `bot_id, timestamp`, lưu `equity`, `realized_pnl`, `unrealized_pnl`, `metrics_json` để nhìn quá trình. `bot_leaderboard_metrics` lại là snapshot đã tính sẵn theo composite key `(bot_id, data_source)` để một bot có thể đồng thời có metric `DRY_RUN` và `HISTORICAL`. `LeaderboardMetricsCalculator` ưu tiên dữ liệu dry-run nếu đủ ít nhất 7 ngày; nếu không thì fallback sang backtest historical. Nghĩa là telemetry là nguyên liệu thời gian, còn leaderboard metrics là projection so sánh nhanh cho UI/bảng xếp hạng.

**Câu chốt khi bảo vệ:** Telemetry là chuỗi điểm thô theo thời gian; leaderboard metrics là kết quả đã tính sẵn để xếp hạng.

### Sơ đồ ERD 17 — Ba lớp lưu vết backend cho executor không cùng mục đích

```mermaid
flowchart LR
  A["raw_events\nmọi inbound frame\nheartbeat / ack / audit-push / execution_event"] --> B["SpringDataRawEventRepository\nquery theo system/user/subscription"]
  C["execution_event\nimmutable event log\nsignal_id + sequence"] --> D["EventHistoryController\nGET /api/executor/events"]
  E["execution_state\n1 snapshot / signal_id"] --> F["ExecutorRecoveryController\nPOST /api/executor/recovery"]
  G["SyncExecutionEventUseCase"] --> C
  G --> E
  C -->|"repair-on-read rebuild"| E
```

### Sơ đồ ERD 18 — Ba API đọc khác nhau đang nhìn ba lớp dữ liệu khác nhau

```mermaid
flowchart TD
  A["Monitoring / logs UI"] --> B["raw_events"]
  C["Executor muốn kéo history theo signal"] --> D["execution_event"]
  E["Executor muốn phục hồi current state"] --> F["execution_state"]
  B --> G["system logs / user logs / subscription logs"]
  D --> H["window theo signalId + sequence range"]
  F --> I["snapshot lastSequence + signal/order/position state"]
```

### Sơ đồ ERD 19 — `execution_state` là projection có thể được sửa lại từ `execution_event`

```mermaid
flowchart LR
  A["execution_event\nappend-only"] --> B["rebuildState(signalId, persistedEvents)"]
  B --> C["ExecutionState\nsignal_state / order_state / position_state\nlast_sequence / last_event_time / closed_at"]
  D["executionStatePort.getState(signalId)"] --> E["loadCurrentStateWithRepair(...)"]
  A --> E
  E -->|"state lệch hoặc thiếu"| F["executionStatePort.upsertState(rebuiltState)"]
  F --> C
```

### ERD 91 — `raw_events` và `execution_event` khác nhau ở bản chất nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cả hai đều là “log event”, vậy vì sao backend phải giữ cả `raw_events` lẫn `execution_event`?

**Ví dụ như cho người 10 tuổi:** Một hộp giữ tất cả thư đi vào nhà, kể cả thư chào hỏi, thư báo giờ, thư xác nhận. Một cuốn sổ khác chỉ ghi lại các bước chính của một bài toán cụ thể theo thứ tự cần giải.

**Giải thích đúng kỹ thuật:** `raw_events` là append-only log cho mọi inbound message từ executor như `heartbeat`, `ack`, `audit-push`, `replay-*`, và cả `execution_event`. Nó giàu ngữ cảnh forensic, connection, correlation, ownership subscription. `execution_event` thì hẹp hơn: chỉ giữ các event runtime chuẩn hóa theo `signal_id`, `sequence`, `event_type` để phục vụ state machine và history theo signal. Nói cách khác, `raw_events` là log thô đa loại; `execution_event` là log nghiệp vụ đã chuẩn hóa cho execution lifecycle.

**Câu chốt khi bảo vệ:** `raw_events` giữ mọi thứ đi vào; `execution_event` chỉ giữ những bước runtime chuẩn hóa của một signal.

### ERD 92 — Vì sao recovery API đọc `execution_state` chứ không quét `execution_event` mỗi lần?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `execution_event` là log bất biến mạnh hơn, tại sao `/api/executor/recovery` không rebuild từ log ngay trong mọi request?

**Ví dụ như cho người 10 tuổi:** Muốn biết chiếc xe đang ở đâu bây giờ, em nhìn vị trí hiện tại trên bản đồ trước. Chỉ khi nghi bản đồ sai em mới tua lại toàn bộ nhật ký hành trình để dựng lại.

**Giải thích đúng kỹ thuật:** `ExecutorRecoveryController` gọi `executionStatePort.getState(signalId)` và trả về snapshot `lastSequence`, `signalState`, `orderState`, `positionState`, `lastEventTime`, `closedAt`. Đây là projection current-state tối ưu cho recovery vì executor chỉ cần biết đang dừng ở sequence nào và trạng thái hiện tại là gì. Việc scan toàn bộ `execution_event` trong mọi request sẽ đắt hơn và lặp lại cùng một phép tính. Backend chỉ rebuild từ log khi phát hiện lệch trong `SyncExecutionEventUseCase.loadCurrentStateWithRepair(...)`.

**Câu chốt khi bảo vệ:** Recovery đọc snapshot trước; chỉ khi nghi snapshot lệch mới dựng lại từ event log.

### ERD 93 — `execution_state` có phải là nguồn sự thật cuối cùng không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `execution_state` là current snapshot, có thể coi nó là truth tuyệt đối không?

**Ví dụ như cho người 10 tuổi:** Tấm bảng ngoài lớp cho biết bài học hiện tại, nhưng nếu có ai viết sai, cô vẫn có thể mở sổ ghi bài từng tiết để sửa lại bảng cho đúng.

**Giải thích đúng kỹ thuật:** `execution_state` là projection tiện cho current-state read, không phải log bất biến. `SyncExecutionEventUseCase.loadCurrentStateWithRepair(...)` đọc `execution_event`, rebuild state theo sequence, rồi `upsertState(rebuiltState)` nếu snapshot hiện tại thiếu hoặc lệch. Điều đó chứng minh execution state có thể được sửa lại từ log chuẩn. Vì vậy khi hội đồng hỏi “truth nằm ở đâu”, câu trả lời trung thực là: current snapshot nằm ở `execution_state`, nhưng log bất biến để repair snapshot nằm ở `execution_event`.

**Câu chốt khi bảo vệ:** `execution_state` là current projection mạnh, nhưng `execution_event` mới là nền để kiểm tra và sửa lại projection đó.

### ERD 94 — Tại sao `/api/executor/events` phân trang theo `sequence` thay vì theo thời gian?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao `EventHistoryController` nhận `signalId`, `fromSequence`, `limit` thay vì query thuần theo timestamp?

**Ví dụ như cho người 10 tuổi:** Nếu em đang kể câu chuyện theo số trang, người nghe dễ nói “cho tôi xem tiếp từ trang 8”. Dùng giờ phút sẽ khó chắc rằng mình không bỏ sót hay đọc lặp.

**Giải thích đúng kỹ thuật:** `execution_event` được tổ chức quanh invariant `signal_id + sequence`, và `ExecutionEventPort.findBySignalIdAndSequenceRange(...)` trả event theo thứ tự tăng dần của sequence. Với một state machine theo signal, thứ quan trọng nhất cho replay là thứ tự logic chứ không chỉ thời gian đồng hồ. `sentAt` và `exchangeTime` vẫn được giữ để audit, nhưng recovery/history pagination bám theo sequence giúp xác định chính xác “đã xử lý tới đâu” và “còn thiếu đoạn nào”.

**Câu chốt khi bảo vệ:** Replay của signal cần thứ tự logic theo sequence trước, thời gian chỉ là metadata bổ sung.

### ERD 95 — Khi recovery trả `UNKNOWN/NONE`, backend đang nói điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `/api/executor/recovery` trả `signalState = UNKNOWN`, `orderState = NONE`, `positionState = NONE`, có phải signal đã thất bại không?

**Ví dụ như cho người 10 tuổi:** Khi cô lục sổ mà chưa thấy tên bài tập, điều đó có nghĩa là cô chưa có hồ sơ về nó, chứ chưa chắc em đã làm sai bài.

**Giải thích đúng kỹ thuật:** `ExecutorRecoveryController` dùng default fallback này khi `executionStatePort.getState(signalId)` trả rỗng. Đây là semantic “backend chưa có snapshot hiện biết cho signal đó”, không phải verdict rằng order failed hay position closed. API convenience này giúp executor có phản hồi rõ ràng cho signal lạ hoặc chưa từng sync event. Vì vậy `UNKNOWN/NONE` là trạng thái “chưa biết/không có snapshot”, không nên diễn giải thành lỗi giao dịch.

**Câu chốt khi bảo vệ:** `UNKNOWN/NONE` nghĩa là backend chưa có state hiện biết, không tự động đồng nghĩa với thất bại giao dịch.

### ERD 96 — Một `signal_id` có bao nhiêu dòng ở `execution_event` và `execution_state`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cardinality đúng của execution backend là gì khi nhìn theo `signal_id`?

**Ví dụ như cho người 10 tuổi:** Một trận bóng có nhiều mốc diễn biến như giao bóng, ghi bàn, kết thúc; nhưng bảng tỷ số hiện tại của trận đó chỉ có một dòng duy nhất ở thời điểm em nhìn.

**Giải thích đúng kỹ thuật:** `execution_event` là log 1-n theo `signal_id`: một signal có thể sinh nhiều event `signal.accepted`, `order.placed`, `order.filled`, `position.updated`, `position.closed`… và sequence tăng dần. `execution_state` thì 1-1 theo `signal_id`, giữ snapshot mới nhất của ba trục state và `lastSequence`. Đây là pattern rất điển hình của event log + materialized current view. Nó cho phép history đầy đủ mà vẫn trả recovery nhanh.

**Câu chốt khi bảo vệ:** Mỗi signal có nhiều execution event, nhưng chỉ một execution state snapshot hiện tại.

### ERD 97 — `raw_events(bot_id, idempotency_key)` và `execution_event(event_id)` đang bảo vệ hai việc khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao hệ thống vừa cần idempotency ở `raw_events`, vừa cần uniqueness ở `execution_event`?

**Ví dụ như cho người 10 tuổi:** Cổng trường chặn em quẹt cùng một vé hai lần để vào lại; còn trong sổ lớp, mỗi bài làm vẫn có mã riêng để không ghi trùng bài.

**Giải thích đúng kỹ thuật:** `raw_events` dùng unique logic theo `bot_id + idempotency_key` để chống persist trùng của cùng một inbound envelope từ executor. Đây là lớp bảo vệ ở rìa ingest protocol. `execution_event` lại unique theo `event_id`, bảo vệ log nghiệp vụ sau khi event đã được chấp nhận vào state machine của signal. Một cái chống duplicate message ở cửa vào; cái kia chống duplicate business event ở log chuẩn hóa. Hai lớp này bổ sung nhau chứ không thay thế nhau.

**Câu chốt khi bảo vệ:** Idempotency ở `raw_events` chặn thư trùng; uniqueness ở `execution_event` chặn nghiệp vụ trùng sau khi đã vào state machine.

### ERD 98 — Vì sao backend có cả system logs, user logs và subscription logs?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `raw_events` đã là một bảng chung, tại sao repository còn phải tách `findSystemExecutionLogs`, `findUserExecutionLogs`, `findSubscriptionExecutionLogs`?

**Ví dụ như cho người 10 tuổi:** Cùng một camera an ninh, bảo vệ toàn trường xem được mọi lớp; phụ huynh chỉ nên xem khu của con mình; còn giáo viên chủ nhiệm chỉ cần xem đúng một nhóm học sinh.

**Giải thích đúng kỹ thuật:** `SpringDataRawEventRepository` có ba loại query vì audience khác nhau cần scope khác nhau. System logs đọc toàn cục. User logs lọc theo các `bot_id` mà user đang có liên quan. Subscription logs còn hẹp hơn, lọc theo `user_subscription_id`, vì cùng một bot có thể có nhiều trader khác nhau. Đây không chỉ là tối ưu query; nó là ranh giới quyền nhìn và ngữ nghĩa ownership. Nếu chỉ lọc theo `bot_id`, trader có thể thấy log của subscription không phải của mình.

**Câu chốt khi bảo vệ:** Cùng một bảng log, nhưng quyền xem và đơn vị ownership khác nhau nên query cũng phải tách.

### ERD 99 — `raw_events` có vai trò gì trong monitoring mà `execution_event` không thay được?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `execution_event`, tại sao monitoring/log UI còn phải đọc từ `raw_events`?

**Ví dụ như cho người 10 tuổi:** Nhật ký thi đấu chỉ ghi các bàn thắng và thẻ phạt; còn phòng điều hành cần cả log mở cửa sân, kiểm tra âm thanh, và tin nhắn từ trọng tài.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter` format log message trực tiếp từ `RawEventEntity.type` và payload cho các loại như `ingest`, `audit-push`, `heartbeat`, `execution_event`, `ack`. Nghĩa là monitoring cần bức tranh vận hành rộng hơn execution lifecycle đơn thuần. `execution_event` chỉ đủ cho runtime state machine theo signal, nhưng không chứa heartbeat connectivity, audit push balance snapshot, hay nhiều envelope thô khác. Vì vậy raw log vẫn là lớp bắt buộc cho operations UI và forensic tổng quát.

**Câu chốt khi bảo vệ:** Monitoring vận hành cần log thô đa loại; `execution_event` chỉ đủ cho vòng đời thực thi của signal.

### ERD 100 — Khi forensic một sự cố executor, nên đi theo thứ tự bảng nào ở backend?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend bị hỏi “signal này đã vào chưa, đã sync state chưa, và operator thấy log gì”, nên lần theo thứ tự nào?

**Ví dụ như cho người 10 tuổi:** Muốn giải một vụ việc, em xem camera cổng trước, rồi xem sổ nhật ký chi tiết của lớp, cuối cùng nhìn bảng trạng thái hiện tại ngoài cửa phòng.

**Giải thích đúng kỹ thuật:** Thứ tự hợp lý là: `raw_events` để xác nhận backend thật sự nhận frame nào, từ connection nào, correlation nào, thuộc subscription nào; `execution_event` để xác nhận signal đó đã được chuẩn hóa thành chuỗi event nghiệp vụ nào, sequence đến đâu; `execution_state` để biết snapshot hiện tại backend đang tin là gì; sau cùng mới nhìn các API read side như `/api/executor/events`, `/api/executor/recovery`, hoặc monitoring projections. Cách đi này tách rõ inbound evidence, normalized lifecycle, và current snapshot.

**Câu chốt khi bảo vệ:** Forensic backend nên đi từ `raw_events` sang `execution_event`, rồi mới chốt ở `execution_state`.

### Sơ đồ ERD 20 — Chuỗi định danh của executor từ HTTP header tới session thật

```mermaid
flowchart LR
  A["Authorization: Bearer wsToken"] --> B["ExecutorHandshakeInterceptor\nsession.attributes.wsToken"]
  B --> C["frame handshake\nbotId + timestamp + payload + signature"]
  C --> D["ExecutorWebSocketHandler.handleHandshake(...)"]
  D --> E["findActiveByBotIdAndWsToken(botId, wsToken)"]
  E --> F["subscriptions\nuser_subscription_id\nuser_id\nbot_id\nws_token"]
  D --> G["ExecutorSessionRegistry.register(...)"]
  D --> H["markExecutorConnected(subscriptionId, true)"]
  D --> I["Redis markOnline(wsToken, 30s)"]
  D --> J["ACK payload.ack_type = handshake"]
```

### Sơ đồ ERD 21 — Reconnect và replay sau reconnect là hai vòng khác nhau nhưng nối với nhau

```mermaid
flowchart TD
  A["ResilientWebSocketClient.run()"] --> B["handshake ACK hợp lệ"]
  B --> C["on_resync(startup|reconnect)"]
  C --> D["local ExecutionRecoveryManager"]
  D --> E["replay-request\nsignalId + fromSequence"]
  E --> F["backend handleReplayRequest(...)"]
  F --> G["execution_event\nfindBySignalIdAndSequenceRange"]
  G --> H["replay-response"]
  H --> I["replay_event(...) vào SQLite local"]
  I --> J["recovery_state.bootstrap_sequence"]
```

### Sơ đồ ERD 22 — `audit-push(balance_snapshot)` là write path riêng tới dashboard truth

```mermaid
flowchart LR
  A["engine._balance_sync_loop"] --> B["fetch_balance() từ exchange"]
  B --> C["frame audit-push\nkind=balance_snapshot"]
  C --> D["AuditPushEventHandler"]
  D --> E["raw_events\ntype=audit-push"]
  D --> F["BalanceSyncUseCase"]
  F --> G["JpaPortfolioSyncAdapter.syncBalance(...)"]
  G --> H["portfolio_accounts"]
  G --> I["user_portfolios"]
  G --> J["portfolio_balance_history"]
  G --> K["portfolio_aggregate_history"]
```

### ERD 101 — `ws_token`, handshake signature, `session.id`, `source_conn_id` khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Bốn thứ này đều dính tới kết nối executor, vậy vai trò chính xác của từng cái là gì?

**Ví dụ như cho người 10 tuổi:** Một bạn đi học có thẻ học sinh, chữ ký trên đơn xin vào lớp, số ghế đang ngồi hôm nay, và camera ghi bạn đi vào bằng cửa nào. Chúng đều nói về cùng một bạn, nhưng trả lời các câu hỏi khác nhau.

**Giải thích đúng kỹ thuật:** `ws_token` là transport credential bền hơn, được gửi trong `Authorization: Bearer ...` và còn đối chiếu với subscription active qua `botId + wsToken`. Handshake signature là chữ ký HMAC dùng chính `ws_token` để chứng minh frame handshake chưa bị sửa và còn mới theo timestamp. `session.id` là định danh runtime của WebSocket session trong tiến trình server, dùng cho registry và cleanup. `source_conn_id` trong `raw_events` là dấu vết backend lưu lại để biết frame nào đến từ connection nào, rất hữu ích cho forensic, routing và audit.

**Câu chốt khi bảo vệ:** `ws_token` là credential, signature là proof, `session.id` là handle runtime, còn `source_conn_id` là dấu vết audit của connection.

### ERD 102 — Vì sao handshake vừa cần `Bearer wsToken` vừa cần frame HMAC ký nữa?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu interceptor đã lấy được `wsToken` từ header rồi, tại sao handshake còn phải ký HMAC thêm một lần nữa?

**Ví dụ như cho người 10 tuổi:** Đưa thẻ vào cổng chứng minh em có quyền vào trường; ký tên trên phiếu vào lớp chứng minh chính em đang chủ động gửi đúng tờ phiếu đó ở đúng thời điểm.

**Giải thích đúng kỹ thuật:** Interceptor chỉ trích `wsToken` từ header và gắn vào session attributes. Nó chưa chứng minh frame handshake hiện tại đúng là do bên giữ token hợp lệ tạo ra và chưa bị sửa. `ExecutorWebSocketHandler` còn kiểm tra `botId`, `timestamp`, freshness cửa sổ 300 giây, rồi tự tính lại HMAC trên `botId|timestamp|payloadBase64` bằng chính `wsToken` làm secret. Nhờ vậy, header và frame ký bổ sung cho nhau: một bên gắn credential vào kênh, bên kia xác minh payload handshake.

**Câu chốt khi bảo vệ:** Header cho backend biết “ai đang tới”, còn HMAC handshake cho backend biết “gói dữ liệu này có đúng và còn mới không”.

### ERD 103 — Handshake ACK và heartbeat ACK nói điều gì, và chúng không nói điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi backend trả `ack_type = handshake` hay `ack_type = heartbeat`, có thể kết luận điều gì?

**Ví dụ như cho người 10 tuổi:** Cô giáo gật đầu khi em bước vào lớp chỉ có nghĩa cô đã nhận em vào chỗ ngồi. Sau đó cứ mỗi lúc em giơ tay báo “em vẫn ở đây”, cô gật đầu lại để xác nhận đường liên lạc còn sống.

**Giải thích đúng kỹ thuật:** ACK `handshake` hoặc `subscribe` cho biết backend đã chấp nhận kết nối executor cho `botId + wsToken`, đã gắn context user/subscription vào session, đăng ký registry và đánh dấu online. ACK `heartbeat` cho biết backend vừa nhận frame heartbeat và duy trì TTL online tiếp. Chúng không chứng minh signal delivery thành công, không chứng minh order đã được đặt, và cũng không thay thế execution-event ACK. Đây là ACK của control-plane, không phải ACK của trading outcome.

**Câu chốt khi bảo vệ:** `ack_type` của handshake/heartbeat chỉ xác nhận kênh và session, không xác nhận kết quả giao dịch.

### ERD 104 — `replay-request` qua WebSocket khác gì với `GET /api/executor/events`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đều lấy lịch sử event theo signal, tại sao hệ thống vừa có replay qua WebSocket vừa có REST history endpoint?

**Ví dụ như cho người 10 tuổi:** Một cách là em đang gọi điện và xin nhắc lại ngay trong cuộc gọi; cách kia là em lên văn phòng xin bản photo hồ sơ để tự đọc sau.

**Giải thích đúng kỹ thuật:** `replay-request` là contract control-plane giữa local executor và backend trong phiên WebSocket đang sống; local `on_resync(...)` gửi `signalId + fromSequence`, backend trả `replay-response` với danh sách event để local recovery manager tiếp tục dựng lại state. `GET /api/executor/events` lại là REST read endpoint phục vụ query theo `signalId`, `fromSequence`, `limit`, hữu ích cho debug, admin hoặc tooling ngoài phiên socket. Cùng đọc `execution_event`, nhưng một nhánh tối ưu cho recovery runtime, nhánh kia tối ưu cho query/read side.

**Câu chốt khi bảo vệ:** WebSocket replay là control-plane cho executor đang reconnect; REST history là read API cho tra cứu và tooling.

### ERD 105 — `recovery_state` ở SQLite local khác `execution_state` ở backend ở đâu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nghe tên đều là “recovery/state”, vậy tại sao cần cả `recovery_state` local lẫn `execution_state` backend?

**Ví dụ như cho người 10 tuổi:** Một cuốn sổ của em ghi “hôm qua em đã chép bài tới trang 12 khi khôi phục lại vở”; còn bảng của cô ngoài lớp ghi “hiện bài học của lớp đang ở trang nào”.

**Giải thích đúng kỹ thuật:** `recovery_state` local chỉ ghi bootstrap marker theo `signal_id -> bootstrap_sequence, recovered_at`, tức local đã phục hồi tới đâu trong quá trình recovery. Nó không phải full execution snapshot. `execution_state` backend lại là current projection đầy đủ của một signal: `signal_state`, `order_state`, `position_state`, `last_sequence`, `last_event_time`, `closed_at`. Một cái là checkpoint riêng cho local recovery workflow; cái kia là current-state projection phục vụ platform read/recovery API.

**Câu chốt khi bảo vệ:** `recovery_state` đánh dấu local đã bootstrap tới đâu; `execution_state` mô tả backend đang tin signal đang ở trạng thái nào.

### ERD 106 — `audit-push(balance_snapshot)` khác `execution_event` ở mặt nghiệp vụ thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao balance snapshot không đi chung qua `execution_event` luôn cho đơn giản?

**Ví dụ như cho người 10 tuổi:** Một sổ ghi diễn biến của từng trận bóng; sổ khác ghi cuối ngày đội còn bao nhiêu bóng, bao nhiêu áo, bao nhiêu tiền trong quỹ. Cùng là thông tin về đội, nhưng không cùng loại sự kiện.

**Giải thích đúng kỹ thuật:** `execution_event` gắn với state machine của một `signal_id` và các bước như order placed/filled, position updated/closed. `audit-push(balance_snapshot)` lại là snapshot tài khoản theo subscription: `total`, `free`, `used`, `currency`, `exchange`, `unrealizedPnl`, `executionMode`, timestamp. Vì vậy backend route nó sang `BalanceSyncUseCase` và portfolio tables thay vì cố nhét vào execution lifecycle. Nếu trộn hai loại này vào một model, state machine theo signal sẽ bị ô nhiễm bởi snapshot tài khoản mang semantics hoàn toàn khác.

**Câu chốt khi bảo vệ:** `execution_event` kể chuyện của một signal; `balance_snapshot` kể chuyện của tài khoản.

### ERD 107 — Tại sao balance snapshot vừa vào `raw_events` vừa vào portfolio tables?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `AuditPushEventHandler` đã sync balance vào `portfolio_accounts`, tại sao còn persist thêm raw audit trail?

**Ví dụ như cho người 10 tuổi:** Khi nhận phiếu báo quỹ lớp, cô vừa ghi con số mới vào sổ tổng, vừa giữ lại tờ phiếu gốc để nếu có tranh cãi còn đối chiếu được.

**Giải thích đúng kỹ thuật:** `AuditPushEventHandler` làm hai việc tách biệt. Nó persist một `RawEvent` type `audit-push` để giữ bằng chứng thô: ai gửi, từ connection nào, payload gì, lúc nào. Sau đó nếu `kind` là `balance_snapshot`, nó mới parse số liệu rồi gọi `BalanceSyncUseCase -> JpaPortfolioSyncAdapter` để cập nhật read models như `portfolio_accounts`, `user_portfolios`, và hai bảng history. Một bên là audit trail bất biến, một bên là projection phục vụ dashboard.

**Câu chốt khi bảo vệ:** `raw_events` giữ chứng cứ gốc; portfolio tables giữ số đã được chuẩn hóa để đọc nhanh.

### ERD 108 — Hệ thống suy ra `overallStatus` từ những tín hiệu nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi dashboard nói hệ thống `UP`, `DEGRADED` hay `DOWN`, nó đang dựa vào bảng hay tín hiệu nào?

**Ví dụ như cho người 10 tuổi:** Muốn biết bạn trực ban có đang làm tốt không, cô vừa nhìn xem bạn có còn ở trong lớp không, vừa nhìn xem lần cuối bạn báo cáo là khi nào.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter.getSystemConnectivityHealth()` lấy hai nguồn khác nhau: `executorOnlineStatusPort.isAnyOnline()` để biết có executor nào còn giữ TTL online trong Redis không, và `SpringDataRawEventRepository.findLatestHeartbeat()` để biết heartbeat gần nhất trong `raw_events` đã cũ tới đâu. Sau đó nó combine thành `executorConnectionStatus`, `heartbeatStatus`, và `overallStatus` theo rule riêng. Vì vậy health ở đây là tín hiệu tổng hợp, không phải chỉ đọc một boolean duy nhất.

**Câu chốt khi bảo vệ:** Connectivity health của Marcus là kết quả ghép từ TTL online và tuổi của heartbeat gần nhất.

### ERD 109 — Vì sao heartbeat vẫn cần thiết dù đã có Redis TTL online?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `markOnline(wsToken, 30)` đã gia hạn TTL rồi, heartbeat raw event còn giá trị gì?

**Ví dụ như cho người 10 tuổi:** Đèn phòng sáng cho em biết trong nhà có người, nhưng nhật ký giờ vào ra mới cho biết người đó đã báo danh đều đặn hay vừa im lặng quá lâu.

**Giải thích đúng kỹ thuật:** TTL online trong Redis chỉ giúp biết token nào còn “sống” ở mức coarse-grained và tiện cho status nhanh. Heartbeat raw event cung cấp timestamp thật để read side phân biệt `UP`, `DEGRADED`, `DOWN`, hiển thị `lastHeartbeatAt`, và giữ audit trail vận hành. Nếu chỉ có TTL, backend biết “có ai đó còn online gần đây” nhưng mất khả năng xem nhịp heartbeat như một time signal trong log. Hai thứ bổ sung nhau: TTL cho liveness tức thời, raw heartbeat cho observability.

**Câu chốt khi bảo vệ:** Redis TTL trả lời “còn online không”; heartbeat log trả lời “nhịp sống gần đây có khỏe không”.

### ERD 110 — Khi local báo `Invalid handshake response type=signal`, nên điều tra theo thứ tự nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Đây là một lỗi rất kỹ thuật: local chờ ACK handshake nhưng lại nhận `signal` hoặc frame sai loại. Nên lần theo đường nào?

**Ví dụ như cho người 10 tuổi:** Nếu em vừa mở cửa lớp mà cô chưa điểm danh đã phát luôn bài kiểm tra, có thể trật thứ tự vào lớp, nhầm danh sách, hoặc em đang nghe nhầm loa của lớp khác.

**Giải thích đúng kỹ thuật:** Bắt đầu từ `ExecutorHandshakeInterceptor` xem `Authorization: Bearer wsToken` có được gắn vào session không; tiếp theo kiểm `ExecutorWebSocketHandler.handleHandshake(...)` có trả ACK `ack_type=handshake` hay trả error `invalid_handshake`, `expired_handshake`, `invalid_signature`, `unauthorized`; sau đó nhìn `subscriptions` và `findActiveByBotIdAndWsToken(...)` để chắc `botId + wsToken` map đúng subscription active; cuối cùng mới xem local `ws_client._perform_handshake()` có coi frame đó là valid ACK hay không. Đây là bài toán thứ tự control-plane, chưa phải bài toán trading.

**Câu chốt khi bảo vệ:** Lỗi handshake nên điều tra từ credential, thứ tự frame và subscription mapping trước khi đụng tới logic đặt lệnh.

### Sơ đồ ERD 23 — Ba endpoint bot dùng cùng lớp HMAC nhưng tách ba nhánh persistence

```mermaid
flowchart LR
  A["SDK client\nbacktest / dry-run / telemetry"] --> B["build_auth_headers\nX-Bot-Api-Key\nX-Timestamp\nX-Signature"]
  B --> C["BotController + @RequireBotSignature"]
  C --> D["BotSignatureInterceptor"]
  D --> E["Redis setIfAbsent\nidem:sig:apiKey:signature\n60s"]
  D --> F["BotSecretProvider + HMAC validator"]
  C --> G["UploadBotBacktestResultUseCase"]
  C --> H["SyncBotDryRunUseCase"]
  C --> I["SyncBotTelemetryUseCase"]
  G --> J["bot_backtest_runs\nbot_historical_portfolios\nbot_historical_closed_trades"]
  H --> K["bot_dry_run_portfolios\nbot_dry_run_positions\nbot_dry_run_closed_trades"]
  I --> L["bot_telemetry_points"]
```

### Sơ đồ ERD 24 — Backtest upload là batch historical, không phải stream live

```mermaid
flowchart LR
  A["BacktestReport"] --> B["SDK dedupe equity_history\ntheo timestamp"]
  B --> C["gzip canonical JSON"]
  C --> D["POST /api/v1/bots/{botId}/backtest-results"]
  D --> E["UploadBotBacktestResultUseCase"]
  E --> F["runId = bt_UUID"]
  F --> G["bot_backtest_runs"]
  F --> H["bot_historical_portfolios\ndata_source=HISTORICAL"]
  F --> I["bot_historical_closed_trades\ndata_source=HISTORICAL"]
  E --> J["LeaderboardMetricsCalculator.recalculateForBot"]
  J --> K["bot_leaderboard_metrics\n(bot_id, data_source)"]
```

### Sơ đồ ERD 25 — Dry-run state, telemetry và analytics đi ba đường đọc khác nhau

```mermaid
flowchart LR
  A["paper trading engine"] --> B["DryRunSyncClient"]
  A --> C["TelemetryClient"]
  B --> D["POST /dry-run/sync"]
  C --> E["POST /telemetry"]
  D --> F["bot_dry_run_portfolios"]
  D --> G["bot_dry_run_positions"]
  D --> H["bot_dry_run_closed_trades"]
  E --> I["bot_telemetry_points"]
  F --> J["GetBotAnalyticsUseCase"]
  H --> J
  J --> K["performance series\nphase=OUT_OF_SAMPLE"]
  F --> L["LeaderboardMetricsCalculator"]
  L --> M["bot_leaderboard_metrics\nsource=DRY_RUN"]
  I --> N["/telemetry/latest\noperational snapshot"]
```

### ERD 111 — HMAC ở REST bot API khác HMAC ở WebSocket handshake của executor thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cùng là HMAC, vậy tại sao Marcus lại có cả REST ký header lẫn handshake WebSocket ký frame?

**Ví dụ như cho người 10 tuổi:** Một lần là em gửi bưu kiện cho trường nên phải ký lên gói hàng; lần kia là em bước vào cổng trường rồi còn phải tự nói đúng mật khẩu ở cửa lớp. Cả hai đều là “chứng minh là mình”, nhưng một cái để gửi đồ, một cái để vào đúng phòng.

**Giải thích đúng kỹ thuật:** Ở bot API, SDK gửi `X-Bot-Api-Key`, `X-Timestamp`, `X-Signature`; backend lấy secret theo API key rồi kiểm HMAC trên body hiện tại, kể cả trường hợp backtest body đã gzip. Ở executor WebSocket, server trước hết nhận `Bearer wsToken` để gắn credential vào session, rồi còn đòi frame handshake ký bằng chính `wsToken` để xác minh payload handshake còn mới và chưa bị sửa. Một bên xác thực bot đang đẩy dữ liệu vào backend; bên kia xác thực executor đang mở kênh nhận signal.

**Câu chốt khi bảo vệ:** Cùng là HMAC nhưng REST bảo vệ đường publish dữ liệu, còn WebSocket handshake bảo vệ đường nhận lệnh của executor.

### ERD 112 — Vì sao cửa sổ chống replay bằng Redis chưa đủ thay cho uniqueness ở database?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu interceptor đã chặn chữ ký trùng trong 60 giây, tại sao backend vẫn còn uniqueness ở `signals` và idempotency ở `raw_events`?

**Ví dụ như cho người 10 tuổi:** Bác bảo vệ trước cổng chỉ giúp chặn việc em chạy vào chạy ra liên tục trong một phút. Nhưng sổ lớp vẫn phải đảm bảo mỗi bạn chỉ có một mã học sinh thật, chứ không thể giao hết cho bác bảo vệ.

**Giải thích đúng kỹ thuật:** Redis `setIfAbsent` trong `BotSignatureInterceptor` chỉ là lá chắn ngoài cùng cho replay ngắn hạn theo cặp `apiKey + signature`, và còn phụ thuộc Redis đang sống. Bên trong, `CaptureSignalUseCase` vẫn kiểm `existsBySignalId`, còn `SignalEntity` giữ `signalId` unique để bảo toàn identity nghiệp vụ lâu dài. Với raw event, `JpaRawEventPersistenceAdapter` lại idempotent theo `(botId, idempotencyKey)` để chịu được race hoặc retry đồng thời. Nói ngắn gọn: Redis chặn spam gần cổng; database giữ sự thật bền vững.

**Câu chốt khi bảo vệ:** Replay window là chốt ngoài ngắn hạn, còn uniqueness database mới là chốt trong dài hạn.

### ERD 113 — Ba endpoint `/backtest-results`, `/dry-run/sync`, `/telemetry` giống nhau ở auth nhưng khác nhau ở data plane thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao Marcus không gom cả ba luồng này vào một endpoint “upload bot data” cho đơn giản?

**Ví dụ như cho người 10 tuổi:** Cùng là đồ em gửi cho cô giáo, nhưng bài kiểm tra, sổ trực nhật và nhiệt kế lớp phải đi vào ba ngăn tủ khác nhau. Nếu dồn hết vào một ngăn, lúc tìm lại sẽ rất rối.

**Giải thích đúng kỹ thuật:** Cả ba endpoint đều đi qua `@RequireBotSignature`, cùng đọc `X-Bot-Api-Key` và cùng so khớp API key với bot thật trong use case. Nhưng write model khác nhau hoàn toàn: backtest upload tạo `runId` rồi ghi `bot_backtest_runs`, `bot_historical_portfolios`, `bot_historical_closed_trades`; dry-run sync ghi snapshot sống vào `bot_dry_run_portfolios`, `bot_dry_run_positions`, `bot_dry_run_closed_trades`; telemetry chỉ ghi `bot_telemetry_points` cho vận hành. Vì semantic khác nhau, Marcus tách endpoint để schema, lifecycle và read path không bị trộn.

**Câu chốt khi bảo vệ:** Auth giống nhau không có nghĩa là dữ liệu giống nhau; Marcus tách endpoint theo nghĩa nghiệp vụ của dữ liệu.

### ERD 114 — Vì sao SDK còn dedupe equity history trước khi upload dù backend đã có unique index?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend đã có unique `(run_id, timestamp)` cho historical portfolio, tại sao client còn tự lọc trùng theo timestamp trước khi gửi?

**Ví dụ như cho người 10 tuổi:** Em nên xếp lại bài vở trước khi nộp, dù cô giáo vẫn có thể phát hiện em nộp hai tờ giống hệt nhau. Một bên là tự vệ sinh trước; một bên là hàng rào cuối.

**Giải thích đúng kỹ thuật:** `BacktestUploadClient._dedupe_equity_history()` giữ một điểm cuối cùng cho mỗi timestamp ngay ở phía SDK trước khi gzip payload. Việc này giảm kích thước upload, tránh gửi rác không cần thiết và làm report gọn hơn. Nhưng backend vẫn phải giữ unique index `(run_id, timestamp)` ở `bot_historical_portfolios` vì client không phải nguồn tin cậy tuyệt đối. Thêm nữa, `runId` được sinh mới cho mỗi upload, nên cùng timestamp ở hai lần benchmark khác nhau vẫn là hai run hợp lệ khác nhau.

**Câu chốt khi bảo vệ:** SDK dọn dữ liệu trước khi gửi; database vẫn là hàng rào cuối cùng chống historical point trùng trong cùng một run.

### ERD 115 — Tại sao analytics historical chỉ đọc `latest run` thay vì trộn mọi run cũ?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi một bot upload nhiều backtest, Marcus đang chọn đường nào để vẽ historical analytics?

**Ví dụ như cho người 10 tuổi:** Nếu em thi thử nhiều lần, lúc cô treo bảng thành tích chính thì thường cô lấy bài thi gần nhất, chứ không ghép tất cả bài cũ thành một bài khổng lồ.

**Giải thích đúng kỹ thuật:** `JpaBotBacktestAdapter.findLatestRun()` lấy `findTopByBotIdOrderByCreatedAtDesc`, còn `GetBotAnalyticsUseCase` luôn bắt đầu từ run này rồi mới đọc `findPortfolioPoints(botId, runId)` và closed trades của chính run đó. Cách làm này giúp bot detail có một historical baseline rõ ràng, không trộn benchmark cũ với benchmark mới. Đổi lại, nếu muốn so nhiều lần chạy với nhau thì phải có màn hình hoặc truy vấn riêng theo `runId`, vì view mặc định không tự ghép mọi backtest.

**Câu chốt khi bảo vệ:** Historical analytics mặc định đại diện cho lần benchmark gần nhất, không phải phép cộng của toàn bộ lịch sử benchmark.

### ERD 116 — Khi một position biến mất khỏi snapshot dry-run mới, backend hiểu điều đó ra sao?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu bot không gửi lại một `positionId` ở snapshot tiếp theo, Marcus có coi đó là lỗi thiếu dữ liệu hay coi như position đã đóng?

**Ví dụ như cho người 10 tuổi:** Danh sách trực nhật hôm nay mà thiếu tên một bạn so với hôm qua thì cô sẽ đánh dấu bạn đó đã rời ca trực hoặc danh sách đã cũ, chứ không giữ mãi trạng thái “đang trực”.

**Giải thích đúng kỹ thuật:** `JpaBotDryRunAdapter.syncSnapshot()` thu `activePositionIds` từ snapshot mới. Sau khi upsert các position còn thấy, adapter quét những position cũ đang `OPEN`; nếu `positionId` không còn nằm trong tập active mới thì nó chuyển sang `CLOSED_OR_STALE`, gắn `closedAt` và `lastSyncedAt` bằng timestamp snapshot. `findLatestState()` sau đó chỉ trả các position còn `OPEN`. Tức là API này là full snapshot semantics: absence không phải diff rỗng, mà là tín hiệu rằng position đó không còn active nữa.

**Câu chốt khi bảo vệ:** Dry-run sync của Marcus là mô hình snapshot đầy đủ; position biến mất sẽ bị backend đóng hoặc đánh dấu stale.

### ERD 117 — Vì sao telemetry tách riêng khỏi dry-run dù vẫn mang equity và PnL?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nhìn payload telemetry cũng có `equity`, `realizedPnl`, `unrealizedPnl`; vậy tại sao không dùng luôn nó cho leaderboard và performance chart?

**Ví dụ như cho người 10 tuổi:** Đồng hồ y tế báo nhịp tim hiện tại, còn sổ điểm thể dục ghi cả quá trình chạy, số vòng, lúc bắt đầu và lúc kết thúc. Cùng có số đo cơ thể, nhưng mục đích khác nhau.

**Giải thích đúng kỹ thuật:** `TelemetryClient` được mô tả rõ là kênh operational telemetry, tách khỏi dry-run state transport. `SyncBotTelemetryUseCase` chỉ ghi một điểm vào `bot_telemetry_points` với `metrics_json`; nó không lưu positions, không lưu closed trades và cũng không gọi refresh leaderboard. Trong khi đó `SyncBotDryRunUseCase` mới ghi portfolio/positions/closed trades rồi kích hoạt `recalculateForBot`. Vì vậy telemetry hợp cho quan sát vận hành ngắn hạn, còn dry-run mới là nguồn dữ liệu đủ cấu trúc cho analytics và leaderboard.

**Câu chốt khi bảo vệ:** Telemetry nói “bot đang khỏe thế nào”, còn dry-run state mới nói “bot đã giao dịch ra sao”.

### ERD 118 — Vì sao chart dùng nhãn `OUT_OF_SAMPLE` còn leaderboard lại dùng `DRY_RUN`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có phải Marcus đang dùng hai tên khác nhau cho cùng một dữ liệu nên hơi thiếu nhất quán?

**Ví dụ như cho người 10 tuổi:** Một bài kiểm tra có thể vừa gọi là “bài thi thử” nếu nhìn theo cách tổ chức, vừa gọi là “điểm ngoài sách mẫu” nếu nhìn theo mục đích đánh giá. Tên khác nhau vì góc nhìn khác nhau.

**Giải thích đúng kỹ thuật:** `GetBotAnalyticsUseCase` trả performance series với phase `HISTORICAL` và `OUT_OF_SAMPLE` để nhấn mạnh ý nghĩa đánh giá theo thời đoạn: phần backtest và phần chạy ngoài mẫu. Trong khi đó leaderboard metrics được lưu theo `LeaderboardDataSource` là `DRY_RUN` hoặc `HISTORICAL`, tức phân loại theo nguồn dữ liệu dùng để tính rank. Cả hai đều có thể dựa trên cùng `bot_dry_run_portfolios`, nhưng một bên là ngôn ngữ chart phase, bên kia là ngôn ngữ source category của bảng xếp hạng.

**Câu chốt khi bảo vệ:** `OUT_OF_SAMPLE` là nhãn trình bày cho chart; `DRY_RUN` là nhãn nguồn dữ liệu cho leaderboard.

### ERD 119 — Khi nào bot đã có dry-run data mà vẫn chưa lên main leaderboard?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu bot đã sync dry-run thành công, tại sao đôi khi vẫn chưa thấy rank DRY_RUN?

**Ví dụ như cho người 10 tuổi:** Em mới chạy bộ được hai hôm thì cô giáo chưa đưa em vào bảng thành tích tháng; cô cần đủ ngày để điểm đó có ý nghĩa hơn.

**Giải thích đúng kỹ thuật:** `LeaderboardMetricsCalculator` không chỉ cần “có dữ liệu”, mà còn cần ít nhất 2 điểm equity và tối thiểu 7 ngày cho nhánh `DRY_RUN`. Nếu chưa đủ cửa sổ này thì nó chưa lưu rank DRY_RUN cho main leaderboard. Sau đó calculator mới thử fallback sang historical bằng latest backtest run để phục vụ nhánh `HISTORICAL`. Vì thế “đã sync được” và “đã đủ điều kiện xếp hạng DRY_RUN” là hai mệnh đề khác nhau.

**Câu chốt khi bảo vệ:** Có dry-run data chưa chắc có DRY_RUN rank; Marcus còn đòi đủ độ dài mẫu trước khi cho lên leaderboard chính.

### ERD 120 — Một lần upload/sync trả 200 hoặc 201 thực sự chứng minh điều gì, và không chứng minh điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Hội đồng có thể hỏi rất gắt: “API thành công thì đã đủ chứng minh bot tốt và leaderboard đã cập nhật xong chưa?”

**Ví dụ như cho người 10 tuổi:** Cô giáo nhận bài của em và nói “đã nộp thành công” chỉ có nghĩa là bài đã vào ngăn bàn đúng quy trình. Nó chưa có nghĩa là em được điểm cao hay bảng xếp hạng lớp đã kịp in lại ngay.

**Giải thích đúng kỹ thuật:** Với ba bot endpoint, mã 200/201 chủ yếu chứng minh payload hợp lệ về auth và schema, bot tồn tại, API key khớp, và projection tương ứng đã được ghi hoặc phản hồi thành công. Nó không tự chứng minh chiến lược sinh lời, không chứng minh máy local của user đang an toàn, và với backtest/dry-run cũng chưa chắc chứng minh leaderboard đã refresh xong vì `recalculateForBot(...)` được gọi theo kiểu best-effort trong `try/catch`. Thành công ở API là thành công vận chuyển và persistence, không phải bằng chứng lợi nhuận.

**Câu chốt khi bảo vệ:** 200/201 xác nhận đường ống dữ liệu chạy đúng; nó không phải giấy bảo hành cho hiệu quả giao dịch hay bảo mật máy người dùng.

### Sơ đồ ERD 26 — Subscribe tạo truth trong `subscriptions` rồi mới cập nhật routing index

```mermaid
flowchart LR
  A["Trader subscribe bot"] --> B["SubscribeBotUseCase"]
  B --> C["findActiveByUserIdAndBotId"]
  C -->|đã có| D["subscriptions\nACTIVE row"]
  C -->|chưa có| E["findAnyActiveWsTokenByUserId\nhoặc generate ws_..."]
  E --> F["save new subscriptions row"]
  D --> G["return wsToken"]
  F --> G
  G --> H["RedisBotSubscriberRoutingAdapter.upsertSubscriber"]
  H --> I["Redis Set\nmarcus:bot:{botId}:subscribers"]
```

### Sơ đồ ERD 27 — User session routing có Redis path và local fallback path

```mermaid
flowchart LR
  A["Marcus terminal / web client"] --> B["POST /routing/sessions"]
  B --> C["UpsertUserSessionUseCase"]
  C --> D["RedisUserSessionRoutingAdapter"]
  D --> E["localSessionsByUser\nlocalServerBySession"]
  D --> F["Redis Set\nmarcus:user:{userId}:sessions"]
  D --> G["Redis KV\nmarcus:session:{sessionId}:server"]
  H["ResolveSessionTargetsUseCase"] --> D
  D --> I["members(user sessions)\n+ multiGet(session->server)"]
  I --> J["serverIds"]
  D -. Redis miss/error .-> K["resolveLocalServerIds(...)"]
  K --> J
```

### Sơ đồ ERD 28 — Hot path dispatch signal hiện tại chủ yếu là Kafka sang local session registry

```mermaid
flowchart LR
  A["CaptureSignalUseCase"] --> B["KafkaSignalProducer\nsend(topic=trading-signals,\nkey=botId)"]
  B --> C["SignalDispatchKafkaConsumer\nrandom UUID groupId per pod"]
  C --> D["SignalFrameBuilder.buildFrame(signal)"]
  D --> E["ExecutorSessionRegistry.broadcastToBot(botId)"]
  E --> F["sessionByWsToken"]
  E --> G["wsTokensByBotId"]
  E --> H["WebSocketSession local pod"]
  I["RedisBotSubscriberRoutingAdapter\nRedisUserSessionRoutingAdapter"] -. control-plane riêng .-> C
```

### Sơ đồ ERD 29 — Analytics cache và invalidation bám theo nguồn dữ liệu thật

```mermaid
flowchart LR
  A["GET /bots/{botId}/analytics/metrics"] --> B["cacheOrLoad\nbot-analytics:metrics:{botId}\nTTL 30s"]
  C["GET /bots/{botId}/analytics/performance-series?range=..."] --> D["cacheOrLoad\nbot-analytics:series:{botId}:{range}\nTTL 30s"]
  E["POST /backtest-results"] --> F["evictBotAnalyticsAndCatalog"]
  G["POST /dry-run/sync"] --> F
  H["POST /telemetry"] -. không evict analytics .-> I["bot_telemetry_points"]
  F --> J["RedisCacheInvalidator"]
  J --> K["evict bot-analytics:*"]
  J --> L["evict marketplace:bots:*"]
  J --> M["evict leaderboard:* và bot-detail"]
```

### ERD 121 — Vì sao `subscriptions` dùng partial unique chỉ cho `ACTIVE`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao migration V20 không giữ unique đơn giản trên `(user_id, bot_id, status)` mà lại chuyển sang index `WHERE status = 'ACTIVE'`?

**Ví dụ như cho người 10 tuổi:** Một học sinh có thể có nhiều phiếu nghỉ học cũ, nhưng tại cùng một thời điểm chỉ nên có đúng một phiếu “đang tham gia lớp” cho đúng một môn. Phiếu cũ vẫn phải giữ lại để xem lịch sử.

**Giải thích đúng kỹ thuật:** `V20__fix_subscription_active_uniqueness.sql` bỏ ràng buộc cũ rồi tạo unique index `uk_subscriptions_user_bot_active` trên `(user_id, bot_id)` nhưng chỉ áp dụng cho các dòng `ACTIVE`. Nghĩa là Marcus cho phép giữ nhiều hàng lịch sử `CANCELED` hoặc trạng thái cũ để audit, nhưng không cho một trader có hai subscription đang hoạt động cho cùng một bot. `JpaUserSubscriptionPersistenceAdapter.findActiveByUserIdAndBotId(...)` và `SubscribeBotUseCase` cũng bám đúng invariant này ở tầng ứng dụng.

**Câu chốt khi bảo vệ:** Marcus không cấm lịch sử lặp lại; Marcus chỉ cấm hai subscription đang sống cho cùng một cặp user-bot.

### ERD 122 — Vì sao nhiều subscription active của cùng user có thể dùng chung một `wsToken`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi user subscribe bot mới, tại sao backend không luôn sinh `wsToken` mới mà lại có thể tái dùng token cũ?

**Ví dụ như cho người 10 tuổi:** Em có thể dùng cùng một thẻ học sinh để vào nhiều phòng chức năng khác nhau trong trường; phòng nào em được vào sẽ do danh sách lớp của phòng đó quyết định, chứ không cần phát thẻ mới cho mỗi phòng.

**Giải thích đúng kỹ thuật:** `SubscribeBotUseCase.createSubscription(...)` trước tiên gọi `findAnyActiveWsTokenByUserId(userId)`. Repository này lấy `findFirstByUserIdAndStatusOrderByCreatedAtAsc`, tức ưu tiên một token active đã tồn tại của user; chỉ khi không có thì mới `generateWsToken()`. Sau đó việc bot nào hợp lệ lại nằm ở `findActiveByBotIdAndWsToken(botId, wsToken)` trong luồng handshake/subscribe WebSocket. Vì vậy `wsToken` đang được mô hình hóa như credential của executor owner, còn subscription row mới là nơi gắn credential đó với từng bot cụ thể.

**Câu chốt khi bảo vệ:** `wsToken` đại diện cho executor của user, còn subscription row mới quyết định token đó được phép đứng dưới bot nào.

### ERD 123 — `subscriptions` và Redis set subscriber, cái nào mới là source of truth?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Marcus vừa có bảng `subscriptions`, vừa có Redis set `marcus:bot:{botId}:subscribers`; vậy backend tin vào cái nào khi hai nơi lệch nhau?

**Ví dụ như cho người 10 tuổi:** Sổ điểm chính ở phòng giáo vụ là bản gốc; bảng trực ở lớp chỉ là bảng tiện để cả lớp nhìn nhanh. Nếu bảng lớp chưa cập nhật, cô giáo vẫn quay về sổ gốc để xử lý đúng.

**Giải thích đúng kỹ thuật:** Truth nghiệp vụ nằm ở `subscriptions`: status, `ws_token`, `executor_connected`, lịch sử start/end đều ở DB. `SubscribeBotUseCase` luôn tìm hoặc tạo active subscription trước, rồi mới `upsertSubscriber` vào Redis set. Redis ở đây là routing index tiện lợi cho control-plane và lookup nhanh, không phải nơi quyết định quyền subscribe cuối cùng. Nếu Redis stale, việc remove/upsert có thể làm lại; còn quyền hợp lệ thật vẫn được kiểm qua DB, đặc biệt trong các bước `findActiveByBotIdAndWsToken(...)`.

**Câu chốt khi bảo vệ:** Redis giúp tìm nhanh, nhưng `subscriptions` mới là sổ gốc quyết định ai thật sự đang subscribe bot nào.

### ERD 124 — Vì sao user-session routing phải giữ cả `user -> sessions` lẫn `session -> server`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `RedisUserSessionRoutingAdapter` không lưu thẳng `user -> server` cho đơn giản mà lại tách hai lớp khóa?

**Ví dụ như cho người 10 tuổi:** Muốn biết một bạn đang ở phòng nào, nhà trường phải biết bạn đó hiện có những vé vào lớp nào, rồi từ từng vé mới biết đang gắn với phòng học nào. Một bạn có thể mở nhiều cửa sổ học cùng lúc.

**Giải thích đúng kỹ thuật:** Adapter lưu `marcus:user:{userId}:sessions` dưới dạng Redis Set để biết một user hiện có những `sessionId` nào, rồi lưu `marcus:session:{sessionId}:server` trong key-value để đổi từng session sang `serverId`. Khi resolve, nó gọi `members(...)` lấy session list, rồi `multiGet(...)` để gom server IDs. Thiết kế hai bước này cho phép một user có nhiều session song song và nhiều session đó có thể cùng trỏ về một hoặc nhiều server khác nhau. Lưu thẳng `user -> server` sẽ làm mất mức hạt session.

**Câu chốt khi bảo vệ:** Marcus route theo session thật, không route theo user một cách phẳng.

### ERD 125 — Local fallback trong routing adapter bảo vệ điều gì khi Redis lỗi?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao `RedisUserSessionRoutingAdapter` còn duy trì `localSessionsByUser` và `localServerBySession` trong memory, thay vì tin hoàn toàn vào Redis?

**Ví dụ như cho người 10 tuổi:** Nếu loa phát thanh của trường tắt, lớp vẫn còn sổ điểm danh riêng để ít nhất giáo viên trong lớp đó biết hôm nay ai đang có mặt. Cả trường không đồng bộ hoàn hảo được, nhưng lớp đó chưa mù hoàn toàn.

**Giải thích đúng kỹ thuật:** `upsertSession(...)` ghi local maps trước, rồi mới thử ghi Redis trong `try/catch`. Lúc resolve, nếu Redis không trả session, không trả server, hoặc ném exception, adapter gom user vào `unresolvedUserIds` rồi gọi `resolveLocalServerIds(...)`. Nghĩa là khi Redis trục trặc, node hiện tại vẫn có thể route dựa trên thông tin session mà chính nó từng thấy. Đây là degraded-mode cục bộ, không phải distributed truth thay thế Redis, nhưng đủ để không làm node đó mù hoàn toàn.

**Câu chốt khi bảo vệ:** Fallback local không thay Redis ở quy mô cụm; nó chỉ giữ khả năng route tối thiểu trên chính node còn sống.

### ERD 126 — Dispatch signal hiện tại có thực sự tra Redis routing trong hot path không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tài liệu nói routing qua Redis, nhưng consumer WebSocket hiện tại đang đi đường nào trong code thật?

**Ví dụ như cho người 10 tuổi:** Sơ đồ trường có thể ghi rằng giáo viên nên tra bảng lớp trung tâm trước khi phát bài, nhưng trong ca học này cô đang cầm thẳng danh sách có sẵn trong lớp để phát cho các bạn đang ngồi ở đó.

**Giải thích đúng kỹ thuật:** `KafkaSignalProducer` gửi signal vào topic `trading-signals` với key là `botId`. `SignalDispatchKafkaConsumer` chỉ inject `ObjectMapper`, `SignalFrameBuilder`, và `ExecutorSessionRegistry`; nó deserialize, build frame rồi gọi thẳng `sessionRegistry.broadcastToBot(botId, frame)`. Consumer này không inject `BotSubscriberRoutingPort` hay `UserSessionRoutingPort`. Hơn nữa `@KafkaListener` dùng group id ngẫu nhiên theo UUID, nên mỗi pod có consumer riêng của mình. Vì vậy ở hot path hiện tại, fan-out xuống executor là local-registry-first; Redis routing structures tồn tại như control-plane riêng, chưa nằm ngay trong vòng lặp dispatch của consumer này.

**Câu chốt khi bảo vệ:** Trong code hiện tại, dispatch signal xuống executor chủ yếu đi Kafka rồi phát vào local session registry của từng pod.

### ERD 127 — `EventHistoryController` khác `ExecutorRecoveryController` ở mục đích dữ liệu thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cả hai API đều liên quan recovery, vậy vì sao Marcus giữ riêng `/api/executor/events` và `/api/executor/recovery`?

**Ví dụ như cho người 10 tuổi:** Một cái là cuốn nhật ký từng việc đã xảy ra theo thứ tự; cái kia là tờ giấy tóm tắt hiện giờ món đồ đang ở trạng thái nào. Muốn điều tra kỹ thì đọc nhật ký, muốn khởi động lại nhanh thì nhìn tờ tóm tắt.

**Giải thích đúng kỹ thuật:** `EventHistoryController` đọc `ExecutionEventPort`, query theo `signalId`, `fromSequence`, `limit`, rồi trả danh sách event append-only cùng `hasMore` và total count. `ExecutorRecoveryController` lại nhận một danh sách `signalIds`, gọi `ExecutionStatePort.getState(signalId)` và trả projection hiện tại: `lastSequence`, `signalState`, `orderState`, `positionState`, `lastEventTime`, `closedAt`. Một cái là event log window để replay/forensic; cái kia là current-state snapshot để bootstrap recovery nhanh hơn.

**Câu chốt khi bảo vệ:** Event history trả chuỗi sự kiện; recovery API trả trạng thái hiện tại đã được nén từ chuỗi đó.

### ERD 128 — Vì sao recovery trả `UNKNOWN/NONE` cho signal lạ thay vì fail cả request?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu một `signalId` không có state trong backend, tại sao controller không ném lỗi ngay mà lại trả `lastSequence=0`, `signalState=UNKNOWN`?

**Ví dụ như cho người 10 tuổi:** Khi em hỏi cô danh sách 10 bạn đã nộp bài, cô không hủy cả buổi chỉ vì 1 bạn chưa có tên; cô vẫn trả danh sách cho 9 bạn còn lại và ghi chú bạn kia là “chưa có thông tin”.

**Giải thích đúng kỹ thuật:** `ExecutorRecoveryController` chỉ trả `400` khi request không có signal IDs. Với từng `signalId`, nếu `executionStatePort.getState(...)` rỗng thì nó xây default recovery info với `lastSequence=0`, `signalState="UNKNOWN"`, `orderState="NONE"`, `positionState="NONE"`. Cách này giúp client bootstrap một batch lẫn lộn gồm signal đã biết và signal chưa từng thấy mà không phải retry toàn bộ. Backend đang coi “không có state” là tình huống dữ liệu hợp lệ ở mức từng item, không phải lỗi transport của whole request.

**Câu chốt khi bảo vệ:** Recovery API ưu tiên tính chịu lỗi theo từng signal, không để một signal lạ làm hỏng cả đợt bootstrap.

### ERD 129 — `user_subscription_id` trong `raw_events` giải quyết bài toán gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao migration V21 phải thêm `user_subscription_id` vào `raw_events` trong khi bảng đã có `bot_id` rồi?

**Ví dụ như cho người 10 tuổi:** Nếu hai bạn cùng học một môn nhưng nộp bài từ hai bàn khác nhau, chỉ ghi “môn Toán” là chưa đủ để biết tờ giấy nào thuộc về ai. Cần thêm tên hoặc mã bàn của từng bạn.

**Giải thích đúng kỹ thuật:** `V21__scope_raw_executor_events_to_subscription.sql` thêm cột `user_subscription_id` và index `(user_subscription_id, received_at)`. Ở runtime, cả `ExecutorEventEventHandler` lẫn `AuditPushEventHandler` đều gắn subscription ID của session vào `RawEvent`. Lý do là nhiều trader có thể chạy executor cho cùng một bot; nếu chỉ nhìn `bot_id` thì audit trail, heartbeat, execution log và balance snapshot sẽ bị trộn ở cấp bot. Khi có `user_subscription_id`, backend tách được ownership của từng luồng executor mà vẫn giữ `bot_id` cho multi-tenancy và ordering.

**Câu chốt khi bảo vệ:** `bot_id` nói event thuộc chiến lược nào; `user_subscription_id` nói event đó thuộc người subscribe nào.

### ERD 130 — Vì sao analytics cache chỉ 30 giây và chủ yếu bị đá khi backtest/dry-run đổi?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao Marcus không cache analytics lâu hơn, hoặc ngược lại không update từng key chính xác ngay sau mọi write?

**Ví dụ như cho người 10 tuổi:** Bảng điểm ngoài lớp có thể treo trong ít phút để đỡ viết đi viết lại, nhưng hễ có bài thi mới hoặc sửa điểm chính thức thì cô sẽ xóa bảng cũ để dán lại. Còn nhiệt độ phòng thay đổi liên tục thì không phải lúc nào cũng đáng để viết lại bảng điểm.

**Giải thích đúng kỹ thuật:** `BotController` cache metrics và performance series theo key `bot-analytics:*` với TTL 30 giây. Khi `POST /backtest-results` hoặc `POST /dry-run/sync` thành công, controller gọi `evictBotAnalyticsAndCatalog(...)`, và `RedisCacheInvalidator` xóa prefix analytics cùng marketplace/leaderboard liên quan. Trong khi đó `POST /telemetry` không gọi đường invalidation này, phù hợp với fact rằng analytics read model hiện đọc từ historical + dry-run, không đọc từ `bot_telemetry_points`. TTL ngắn cộng với prefix eviction là cách an toàn hơn so với cố viết-through mọi biến thể `range` và mọi view liên quan.

**Câu chốt khi bảo vệ:** Marcus chỉ đá analytics cache khi nguồn dữ liệu analytics thật thay đổi; telemetry vận hành không phải nguồn đó.

### Sơ đồ ERD 30 — `execution_event` là event log, `execution_state` là projection được sửa chữa khi cần

```mermaid
flowchart LR
  A["executor_event frame"] --> B["SyncExecutionEventUseCase"]
  B --> C["findByEventId(eventId)\nidempotency check"]
  B --> D["findBySignalIdOrderBySequence\nrebuild if needed"]
  B --> E["validate sequence + transition"]
  E --> F["ExecutionEventAdapter.store(...)"]
  F --> G["execution_event"]
  E --> H["ExecutionStateAdapter\naccept/update/upsert"]
  H --> I["execution_state"]
  B --> J["execution_ack\nOK / ERROR"]
```

### Sơ đồ ERD 31 — Balance sync ghi cả current account, history account và aggregate theo freshness

```mermaid
flowchart LR
  A["audit-push(balance_snapshot)"] --> B["BalanceSyncUseCase"]
  B --> C["JpaPortfolioSyncAdapter.syncBalance"]
  C --> D["lock user_portfolios row"]
  C --> E["upsert portfolio_accounts\nby user_subscription_id"]
  C --> F["append portfolio_balance_history"]
  E --> G["lọc account fresh\nlast_sync_at >= now-24h"]
  G --> H["sum total/free/used/pnl"]
  H --> I["update user_portfolios\nfreshCount/staleCount/dataFreshness"]
  H --> J["append portfolio_aggregate_history"]
```

### Sơ đồ ERD 32 — Decision dashboard suy luận risk từ telemetry lịch sử của từng subscription

```mermaid
flowchart LR
  A["subscription"] --> B["portfolio_balance_history\nfrom subscription start"]
  A --> C["latest portfolio_accounts\nby user_subscription_id"]
  B --> D["baseline total + drawdown"]
  C --> E["latest total + lastSyncAt"]
  D --> F["SubscriptionTelemetry"]
  E --> F
  F --> G["resolveSyncFreshness\nFRESH / STALE / NEVER_SYNCED"]
  G --> H["determineReason"]
  H --> I["HIGH_RISK / NEEDS_REVIEW /\nSLIPPING / SOLID_PERFORMER"]
```

### Sơ đồ ERD 33 — Benchmark trace là lớp quan sát phụ, không được làm hỏng request path

```mermaid
flowchart LR
  A["HTTP signal ingest request"] --> B["RequestCachingFilter"]
  B --> C["BenchmarkTraceFilter\nif enabled && resolveRunId()"]
  C --> D["build trace record\ntraceId/runId/caseId/workerId/signalId"]
  D --> E["filterChain.doFilter(...)"]
  E --> F["response status"]
  F --> G["echo X-Benchmark-* headers"]
  F --> H["append JSONL trace file"]
  H -. best effort only .-> I["ignore write failure"]
```

### ERD 131 — Vì sao duplicate execution event vẫn còn phải chạy nhánh “repair state”?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `eventId` đã tồn tại rồi thì chỉ cần ACK lại là đủ, tại sao use case còn reconcile lại state từ event log?

**Ví dụ như cho người 10 tuổi:** Nếu bạn đã nộp lại đúng tờ bài cũ, cô giáo không chấm lại từ đầu, nhưng cô vẫn có thể nhìn sổ xem điểm tổng hiện tại có bị ghi lệch so với bài đã nộp hay không.

**Giải thích đúng kỹ thuật:** `SyncExecutionEventUseCase` lock theo `signalId`, kiểm `findByEventId(eventId)`, và nếu trùng thì không persist thêm. Tuy nhiên nó không chỉ return ngay; nó còn gọi `reconcilePersistedState(signalId)`, đọc toàn bộ `execution_event` đã lưu rồi `upsertState(rebuildState(...))`. Lý do là duplicate request có thể xảy ra trong lúc projection `execution_state` đang stale hoặc bị thiếu cập nhật. Marcus coi `execution_event` là bằng chứng chuẩn hơn cho việc sửa projection, nên retry duplicate cũng trở thành dịp tự hàn gắn state.

**Câu chốt khi bảo vệ:** Duplicate event không làm sinh thêm log, nhưng vẫn có giá trị như một cơ hội repair `execution_state` từ `execution_event`.

### ERD 132 — Vì sao event đầu tiên bắt buộc là `signal.accepted` với sequence khởi đầu?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao Marcus không cho `order.placed` hay `position.opened` xuất hiện như event đầu tiên nếu local nói rằng nó đã biết bối cảnh trước đó?

**Ví dụ như cho người 10 tuổi:** Cuốn truyện phải có trang mở đầu giới thiệu nhân vật trước khi kể đến cảnh đánh nhau hay kết thúc. Nếu mở sách ra mà đã là trang 15 thì người đọc không còn biết chuyện bắt đầu từ đâu.

**Giải thích đúng kỹ thuật:** `validateStateTransition(...)` quy định rõ: khi chưa có `execution_state`, event đầu tiên phải là `SIGNAL_ACCEPTED`. Sau đó expected sequence được suy ra từ `lastSequence + 1`, hoặc bằng `0` nếu chưa có state. Điều này buộc event stream có gốc rõ ràng để backend có thể rebuild lại `signalState`, `orderState`, `positionState` từ log. Nếu cho phép nhảy vào giữa câu chuyện, cả recovery API lẫn event history sẽ mất điểm neo để diễn giải các transition sau đó.

**Câu chốt khi bảo vệ:** Marcus ép event stream có trang đầu rõ ràng để state có thể được dựng lại một cách quyết định.

### ERD 133 — Vì sao Marcus giữ cả `execution_event` lẫn `execution_state` thay vì chọn một?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `execution_state` đã có `signalState`, `orderState`, `positionState`, `lastSequence`, vậy còn cần bảng `execution_event` để làm gì?

**Ví dụ như cho người 10 tuổi:** Một bên là cuốn nhật ký ghi từng bước em đã làm, bên kia là tờ giấy tổng kết hiện em đang ở bước nào. Chỉ có tờ tổng kết thì nhanh nhưng không điều tra được; chỉ có nhật ký thì đúng nhưng mỗi lần đọc lại rất chậm.

**Giải thích đúng kỹ thuật:** `ExecutionEventEntity` là append-only log có `event_id`, `signal_id`, `sequence`, `event_type`, `payloadJson`, `sent_at`, `exchange_time`. `ExecutionStateEntity` lại là projection một dòng mỗi `signal_id` với ba trục trạng thái, `last_sequence`, `last_event_time`, `closed_at`, và `@Version` cho optimistic locking. `SyncExecutionEventUseCase.loadCurrentStateWithRepair(...)` còn chứng minh hai tầng này được thiết kế đi cùng nhau: nếu projection lệch, backend rebuild lại từ event log rồi `upsertState(...)`.

**Câu chốt khi bảo vệ:** `execution_event` giữ lịch sử bất biến; `execution_state` giữ trạng thái hiện tại để đọc nhanh và có thể dựng lại khi lệch.

### ERD 134 — Marcus xử lý event đến muộn sau `position.closed` như thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu sàn hoặc local gửi thêm `order.placed` hay `position.updated` sau khi signal đã đóng, backend sẽ làm gì?

**Ví dụ như cho người 10 tuổi:** Khi quyển sổ đã ghi “bài kiểm tra kết thúc”, mọi tờ giấy nộp thêm sau đó đều bị xem là đến muộn, không được lén ghim thêm vào giữa bài cũ.

**Giải thích đúng kỹ thuật:** Ở đầu luồng xử lý, `SyncExecutionEventUseCase` nạp current state với repair. Nếu `currentState.isPositionClosed()` là true thì nó trả ACK lỗi ngay với mã `POSITION_CLOSED`, không persist event mới vào `execution_event`. Logic này cũng được test xác nhận. Nghĩa là sau khi terminal state `position.closed` đã được chấp nhận, event stream của signal đó bị đóng lại ở tầng nghiệp vụ, chứ không chỉ là gợi ý cho UI.

**Câu chốt khi bảo vệ:** Sau `position.closed`, Marcus coi signal đó là xong chuyện; event đến muộn bị từ chối ngay từ ingress.

### ERD 135 — Vì sao Marcus dùng cả lock theo `signalId` lẫn optimistic locking ở `execution_state`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Một lớp chống race đã đủ chưa, tại sao lại có cả `ReentrantLock` trong use case và `@Version` trong entity?

**Ví dụ như cho người 10 tuổi:** Khi phát bài kiểm tra, cô vừa xếp học sinh thành một hàng để nộp lần lượt, vừa đóng dấu thời gian lên sổ để nếu ai đó vẫn chen tay vào sau lưng thì cô còn biết sổ đã bị thay đổi lúc nào.

**Giải thích đúng kỹ thuật:** `SyncExecutionEventUseCase` giữ `ConcurrentMap<String, ReentrantLock>` để serial hóa xử lý theo từng `signalId` ngay trong node hiện tại; đây là chốt sớm giúp validate sequence và duplicate theo đúng thứ tự. Ở persistence, `ExecutionStateEntity` có `@Version`, tức JPA còn giữ optimistic locking khi row bị cập nhật. Hai lớp này không trùng hoàn toàn: lock ứng dụng chặn race nội bộ theo signal, còn version là vệ sĩ cuối cùng ở tầng row state nếu có cạnh tranh cập nhật hoặc repair projection.

**Câu chốt khi bảo vệ:** Marcus khóa sớm ở application và giữ thêm chốt version ở persistence để state machine không dễ bị race làm méo.

### ERD 136 — Vì sao `execution_state` tách ba trục `signal/order/position` thay vì một cột trạng thái duy nhất?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có vẻ ba cột trạng thái làm mọi thứ phức tạp hơn, vậy lợi ích kỹ thuật thực sự là gì?

**Ví dụ như cho người 10 tuổi:** Một trận bóng có thể cần biết riêng tỷ số, số thẻ phạt và thời gian thi đấu. Gộp hết thành một dòng “đang ổn” thì nghe đơn giản nhưng mất rất nhiều chi tiết quan trọng.

**Giải thích đúng kỹ thuật:** `ExecutionStateEntity` lưu riêng `signal_state`, `order_state`, `position_state`. Điều này khớp với các rule transition: ví dụ `order.filled` cần `orderState = PLACED`, còn `position.updated` chỉ hợp lệ khi `positionState` là `OPENED` hoặc `UPDATING`. Nếu chỉ có một status phẳng, backend sẽ khó diễn đạt những pha như signal đã `OPEN`, order đã `FILLED`, nhưng position vẫn đang `UPDATING`. Ba trục giúp validate chính xác hơn và hỗ trợ recovery snapshot giàu ngữ nghĩa hơn.

**Câu chốt khi bảo vệ:** Marcus tách ba trục vì signal, order và position không tiến hóa cùng nhịp, nhưng đều cần được đọc và validate riêng.

### ERD 137 — Vì sao aggregate portfolio bỏ qua account stale hơn 24 giờ?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu một account chưa sync lâu nhưng vẫn có số dư cũ, tại sao backend không cộng luôn cho “đủ tiền hơn”?

**Ví dụ như cho người 10 tuổi:** Khi tính tổng tiền tiêu vặt hôm nay, em không nên lấy cả con số trong ví tuần trước nếu chưa mở ví ra kiểm lại. Cộng vào cho đẹp số nhưng sẽ làm kết quả bớt đáng tin.

**Giải thích đúng kỹ thuật:** `JpaPortfolioSyncAdapter` đặt `STALE_HOURS = 24`, lọc `freshAccounts` bằng `isActive && lastSyncAt >= now - 24h`, rồi chỉ cộng các row fresh vào total/free/used/realized/unrealized. Sau đó nó còn gắn `freshAccountsCount`, `staleAccountsCount`, và `dataFreshness = FRESH | PARTIAL | STALE`. Đây là thiết kế “thà ít hơn nhưng đáng tin hơn” cho aggregate current-state. Nếu cộng cả row stale, dashboard có thể nhìn rất giàu nhưng đang pha trộn dữ liệu cũ với dữ liệu mới.

**Câu chốt khi bảo vệ:** Marcus không xem stale account là tiền hiện tại đáng tin cậy, nên aggregate ưu tiên độ đúng hơn độ to của con số.

### ERD 138 — Vì sao balance sync yêu cầu `user_portfolios` đã tồn tại sẵn thay vì tự tạo âm thầm?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `lockExistingAggregate(...)` lại ném lỗi nếu chưa có aggregate, thay vì tiện tay tạo mới luôn trong lần sync đầu?

**Ví dụ như cho người 10 tuổi:** Muốn ghi điểm vào sổ lớp thì trước hết lớp đó phải tồn tại. Nếu tự ý mở sổ mới giữa giờ kiểm tra, giáo viên rất khó biết đó là lớp thật hay một tình huống nhập liệu nhầm.

**Giải thích đúng kỹ thuật:** `JpaPortfolioSyncAdapter.lockExistingAggregate(userId)` dùng `findByUserIdForUpdate(...)` và ném `NoSuchElementException` nếu thiếu aggregate. Test của adapter cũng xác nhận hành vi “missingAggregateThrowsInsteadOfCreatingInTransaction”. Điều này buộc hệ thống khởi tạo portfolio đúng lifecycle trước, rồi balance sync chỉ làm nhiệm vụ cập nhật. Tách initialization khỏi sync path giúp transaction sync gọn hơn và tránh tạo row aggregate một cách vô tình từ context chưa đủ sạch.

**Câu chốt khi bảo vệ:** Marcus coi aggregate creation là bước lifecycle riêng; balance sync không tự ý sinh thêm danh tính portfolio giữa đường.

### ERD 139 — Vì sao Marcus giữ cả `portfolio_balance_history` và `portfolio_aggregate_history`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Hai bảng history này trông khá giống nhau, vậy tại sao không chỉ lưu một loại snapshot?

**Ví dụ như cho người 10 tuổi:** Một sổ ghi tiền của từng ngăn kéo trong nhà, sổ kia ghi tổng tiền của cả căn nhà sau khi bỏ qua những ngăn đã quá lâu chưa kiểm. Cả hai đều là lịch sử tiền, nhưng trả lời hai câu hỏi khác nhau.

**Giải thích đúng kỹ thuật:** `saveAccountHistory(...)` append `portfolio_balance_history` theo từng `user_subscription_id`, `bot_id`, exchange, currency, executionMode, total/free/used/unrealizedPnl tại `snapshotAt`. Sau đó adapter còn append `portfolio_aggregate_history` với tổng đã lọc freshness, cộng thêm `freshAccountsCount`, `staleAccountsCount`, `dataFreshness`. Một bảng phục vụ forensic ở mức account/subscription; bảng kia phục vụ xem aggregate timeline của user sau khi áp quy tắc freshness. Nếu gộp chung, sẽ khó vừa điều tra vi mô vừa đọc nhanh xu hướng tổng.

**Câu chốt khi bảo vệ:** `portfolio_balance_history` kể chuyện từng account; `portfolio_aggregate_history` kể chuyện bức tranh tổng hợp đã qua luật freshness.

### ERD 140 — Benchmark trace filter thật sự kích hoạt khi nào và đảm bảo gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Làm sao Marcus biết request nào là benchmark để trace, và trace đó có làm chậm hay làm hỏng đường ingest không?

**Ví dụ như cho người 10 tuổi:** Chỉ những bài thi được dán nhãn “đợt chấm thử” mới đi qua bàn ghi giờ vào-ra riêng. Bàn ghi giờ đó được phép ghi thêm vào sổ, nhưng không được phép làm bài thi của em bị rớt chỉ vì cây bút của họ hết mực.

**Giải thích đúng kỹ thuật:** `BenchmarkTraceFilter.shouldNotFilter(...)` chỉ bật khi config `enabled = true` và `resolveRunId(request)` tìm ra run ID từ header hoặc body đã được `RequestCachingFilter` cache. Khi chạy, filter tạo `traceId/runId/caseId/workerId/signalId`, cho request đi tiếp, rồi ở `finally` mới gắn lại các header `X-Benchmark-*` và ghi một dòng JSONL với `durationMs`, `status`, `outcome`. Nếu ghi file lỗi, exception bị nuốt. Vì vậy trace là lớp observability phụ, không được phép phá request path chính.

**Câu chốt khi bảo vệ:** Benchmark trace của Marcus là best-effort observability: chỉ bật cho request có run ID và không được quyền làm vỡ đường ingest thật.

### Sơ đồ ERD 34 — System execution logs đọc cùng một kho `raw_events` nhưng scope theo vai trò

```mermaid
flowchart LR
  A["ListSystemExecutionLogsUseCase"] --> B{"role"}
  B -->|ADMIN| C["findSystemExecutionLogs(limit+1, offset)"]
  B -->|TRADER| D["active subscriptions\nof current user"]
  B -->|DEVELOPER| E["authorized botIds"]
  D --> F["findSubscriptionExecutionLogs\nWHERE user_subscription_id IN (...)"]
  E --> G["findUserExecutionLogs\nWHERE bot_id IN (...)"]
  C --> H["raw_events"]
  F --> H
  G --> H
  H --> I["map timestamp + level + source + message"]
  I --> J["nextCursor = offset + limit\nif hasMore"]
```

### Sơ đồ ERD 35 — `overallStatus` là phép giao của heartbeat age và executor online marker

```mermaid
flowchart LR
  A["findLatestHeartbeat()"] --> B["resolveHeartbeatStatus"]
  B --> C["UP <= 330s"]
  B --> D["DEGRADED <= 900s"]
  B --> E["DOWN > 900s or missing"]
  F["executorOnlineStatusPort.isAnyOnline()"] --> G["executorConnectionStatus\nUP / DOWN"]
  C --> H["resolveSystemConnectivityStatus"]
  D --> H
  E --> H
  G --> H
  H --> I["!executorOnline => DOWN"]
  H --> J["executorOnline && heartbeat UP => UP"]
  H --> K["executorOnline && heartbeat not UP => DEGRADED"]
```

### Sơ đồ ERD 36 — `delivery-summary` là phép tính 24 giờ trên `signals`, không phải audit giao vận end-to-end

```mermaid
flowchart LR
  A["subscriptionId"] --> B["load subscriptions row"]
  B --> C["lấy botId"]
  C --> D["find signals của bot\ncreatedAt >= now-24h"]
  D --> E["deriveReturn(signal) > 0\n=> success"]
  D --> F["còn lại => failure"]
  D --> G["max generatedTimestamp\n=> lastDeliveryAt"]
  F --> H["failure > 0 ?\nlastError = E_DELIVERY_FAILURE"]
  E --> I["SubscriptionDeliverySummarySnapshot"]
  G --> I
  H --> I
```

### Sơ đồ ERD 37 — Equity series cho dashboard đi qua normalize rồi mới resample giữ hình dáng

```mermaid
flowchart LR
  A["portfolio_aggregate_history"] --> B["listDashboardEquitySeries"]
  C["current user_portfolios"] --> B
  B --> D["thêm điểm biên from / now nếu cần"]
  D --> E["normalize:\nfilter finite + sort asc"]
  E --> F["appendDistinctPoint:\nsame timestamp => last wins"]
  F --> G["bucket theo range\n1D=1h, 7D=4h, 30D=1d, ALL=30d"]
  G --> H["appendBucketShape:\nfirst / min / max / last"]
  H --> I["ép giữ first point thật"]
  I --> J["append last point thật"]
```

### ERD 141 — Vì sao log của trader phải scope theo `user_subscription_id` thay vì chỉ `bot_id`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu trader chỉ đang theo dõi bot, tại sao backend không lọc log theo `bot_id` cho đơn giản mà lại cần `user_subscription_id`?

**Ví dụ như cho người 10 tuổi:** Hai bạn cùng xem chung một trận bóng, nhưng vé ngồi ở hai khu khác nhau. Nếu chỉ ghi “ai xem trận này” thì không biết tin nhắn nào là dành cho vé của em hay vé của bạn kia.

**Giải thích đúng kỹ thuật:** `listSystemExecutionLogs(...)` tách scope theo vai trò. Với trader, adapter không lấy `bot_id` trực tiếp mà đọc các subscription `ACTIVE` của user rồi gọi `findSubscriptionExecutionLogs(...)`, tức truy vấn `raw_events` theo `user_subscription_id`. Lý do là cùng một bot có thể phát signal cho nhiều trader; audit dành cho trader phải bám đúng delivery target và ngữ cảnh subscription của người đó, không được lẫn log của người khác chỉ vì cùng `bot_id`. `V21__scope_raw_executor_events_to_subscription.sql` và repository query hiện tại thể hiện rõ quyết định này.

**Câu chốt khi bảo vệ:** Với trader, `user_subscription_id` mới là ranh giới audit đúng; `bot_id` một mình không đủ để đảm bảo riêng tư và đúng ngữ cảnh giao hàng.

### ERD 142 — Vì sao system execution logs đọc từ `raw_events` chứ không đọc từ `execution_event`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** `execution_event` nghe có vẻ “chuẩn executor” hơn, vậy tại sao trang system logs lại map từ `raw_events`?

**Ví dụ như cho người 10 tuổi:** Muốn xem chuyện gì xảy ra trong cả ngày, em cần camera ngoài cổng, camera lớp học và sổ trực. Chỉ xem một camera trong lớp thì không biết lúc xe bus đến muộn hay cổng trường bị kẹt.

**Giải thích đúng kỹ thuật:** `execution_event` chỉ là event log chuẩn hóa của state machine executor. Còn `raw_events` rộng hơn: nó chứa heartbeat, ack, ingest, balance snapshot, error, executor event và các payload audit khác. `PortfolioReadAdapter.listSystemExecutionLogs(...)` map trực tiếp `RawEventEntity` thành `ExecutionLogItemSnapshot`, suy level qua `determineLogLevel(...)` và format message qua `formatLogMessage(...)`. Vì mục tiêu của system logs là observability đa lớp, `raw_events` mới là kho đủ rộng; `execution_event` chỉ phù hợp khi cần forensic riêng cho lifecycle một `signal_id`.

**Câu chốt khi bảo vệ:** `execution_event` kể câu chuyện state machine; `raw_events` kể câu chuyện vận hành toàn tuyến, nên system logs phải đứng trên `raw_events`.

### ERD 143 — Vì sao phân trang log dùng `fetch limit + 1` rồi mới tính `nextCursor`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao backend không trả đúng `limit` dòng là xong, mà còn cố tình đọc dư một dòng?

**Ví dụ như cho người 10 tuổi:** Khi chia truyện thành từng gói 5 trang, em lật thử sang trang 6 để biết còn truyện nữa hay không. Em không đưa trang 6 cho bạn ngay, chỉ dùng nó để biết có cần phát vé “xem tiếp” không.

**Giải thích đúng kỹ thuật:** `listSystemExecutionLogs(...)` đặt `fetchLimit = limit + 1`. Sau khi query `raw_events`, nếu số row lớn hơn `limit` thì `hasMore = true`, adapter chỉ cắt `subList(0, limit)` để trả về, còn `nextCursor = offset + limit`. Cách làm này tránh phải chạy thêm một query `COUNT(*)` chỉ để biết còn trang tiếp theo không. Test `listSystemExecutionLogs_hasMore_returnsNextCursor` trong `PortfolioReadAdapterTest` cũng đang khóa hành vi đó.

**Câu chốt khi bảo vệ:** Backend đọc dư một dòng để biết “còn nữa không”, nhờ vậy phân trang rẻ hơn mà không cần query đếm phụ.

### ERD 144 — Vì sao cursor log lỗi định dạng vẫn rơi về offset 0 thay vì trả lỗi?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu client gửi cursor hỏng, tại sao Marcus không trả 400 ngay mà lại âm thầm quay về trang đầu?

**Ví dụ như cho người 10 tuổi:** Nếu em đưa cô thủ thư một tờ giấy ghi số trang bị lem mực, cô có thể mở lại từ đầu quyển để em vẫn đọc được, thay vì bắt em về nhà vì ghi xấu.

**Giải thích đúng kỹ thuật:** Trong `listSystemExecutionLogs(...)`, cursor được parse bằng `Integer.parseInt(cursor.trim())`; nếu ném `NumberFormatException` thì adapter giữ `offset = 0`. Test `listSystemExecutionLogs_withInvalidCursor_defaultsToZeroOffset` xác nhận chính sách này. Đây là lựa chọn UX thiên về chịu lỗi cho màn hình log: log là read path hỗ trợ điều tra, nên cursor hỏng không nên làm hỏng toàn bộ trải nghiệm đọc. Dĩ nhiên điều đó cũng có nghĩa client phải hiểu rằng cursor ở đây chỉ là offset mềm, không phải token bất biến chống giả mạo.

**Câu chốt khi bảo vệ:** Cursor log của Marcus ưu tiên khả năng đọc tiếp; hỏng cursor thì quay về đầu thay vì làm vỡ cả trang observability.

### ERD 145 — Marcus gán mức `ERROR` cho log theo quy tắc nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Trong system logs, điều gì quyết định một dòng là `INFO` hay `ERROR`?

**Ví dụ như cho người 10 tuổi:** Nếu trên phiếu có chữ “lỗi”, hoặc có ô kết quả ghi “FAILED”, cô giám thị sẽ bỏ vào chồng giấy đỏ. Còn không có dấu hiệu đó thì tạm xếp vào chồng giấy bình thường.

**Giải thích đúng kỹ thuật:** `determineLogLevel(...)` trong `PortfolioReadAdapter` có luật rất trực tiếp. Nếu `type` là `error` thì gán `ERROR`. Nếu payload có `status` bằng `FAILED` hoặc `ERROR`, hoặc payload chứa key `error` hay `errorMessage`, nó cũng gán `ERROR`. Ngoài các trường hợp đó thì trả `INFO`. Nghĩa là Marcus chưa có severity taxonomy phong phú kiểu `WARN/DEBUG/TRACE`; log page hiện là lớp quan sát thực dụng, đủ để tô đậm lỗi nghiệp vụ hoặc lỗi vận chuyển dễ thấy nhất.

**Câu chốt khi bảo vệ:** Mức log hiện tại là heuristic thực dụng: bắt mạnh các tín hiệu lỗi rõ ràng, chưa phải hệ phân loại severity đầy đủ.

### ERD 146 — Vì sao `overallStatus` có thể là `DEGRADED` dù executor vẫn đang online?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu Redis hoặc session registry vẫn báo có executor online, tại sao hệ thống không kết luận luôn là `UP`?

**Ví dụ như cho người 10 tuổi:** Bạn em vẫn đang ngồi trong lớp, nhưng đã lâu không giơ tay trả lời điểm danh. Cô biết bạn có mặt, nhưng vẫn thấy có gì đó chậm chạp hoặc không khỏe như bình thường.

**Giải thích đúng kỹ thuật:** `getSystemConnectivityHealth()` lấy hai tín hiệu khác nhau: `executorOnlineStatusPort.isAnyOnline()` cho biết có executor nào còn online marker hay không, còn `resolveHeartbeatStatus(...)` dựa vào heartbeat mới nhất trong `raw_events`. `resolveSystemConnectivityStatus(...)` chỉ trả `UP` khi executor online và heartbeat còn tươi; nếu executor online nhưng heartbeat không còn `UP` thì kết quả là `DEGRADED`. Test ở `PortfolioReadAdapterTest` cũng có case `executorConnectionStatus = UP` nhưng `overallStatus = DEGRADED`. Đây là cách Marcus tách “còn kết nối” khỏi “đang phát tín hiệu sống đủ tươi”.

**Câu chốt khi bảo vệ:** Online chưa đủ để kết luận khỏe; Marcus còn đòi heartbeat đủ mới, nếu không thì chỉ dám nói `DEGRADED`.

### ERD 147 — Vì sao `overallStatus` có thể là `DOWN` dù vẫn còn heartbeat cũ trong `raw_events`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu database vẫn có heartbeat gần đây, vì sao hệ thống vẫn có thể báo `DOWN`?

**Ví dụ như cho người 10 tuổi:** Em thấy trong sổ có dấu điểm danh sáng nay, nhưng lúc này ghế đã trống. Tờ sổ chứng minh bạn từng có mặt, chứ không chứng minh bạn vẫn đang ngồi đó ngay bây giờ.

**Giải thích đúng kỹ thuật:** `resolveSystemConnectivityStatus(...)` ưu tiên tín hiệu online hiện tại. Nếu `executorOnlineStatusPort.isAnyOnline()` trả false, hàm trả `DOWN` ngay cả khi `heartbeatStatus` chưa quá hạn nặng. Lý do là heartbeat trong `raw_events` là dấu vết đã được persist, còn online marker phản ánh liveness hiện thời của kênh executor. Test ở `PortfolioReadAdapterTest` có các assert `executorConnectionStatus = DOWN` đi cùng `overallStatus = DOWN`. Nói cách khác, heartbeat là bằng chứng lịch sử gần, không phải bằng chứng socket đang sống ở thời điểm đọc.

**Câu chốt khi bảo vệ:** Heartbeat cũ chỉ nói “vừa nãy còn sống”; Marcus cần thêm tín hiệu online hiện thời để dám kết luận hệ thống đang `UP`.

### ERD 148 — `delivery-summary` hiện chứng minh được gì, và không chứng minh được gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nhìn vào `success`, `failure` và `lastDeliveryAt` của subscription delivery summary, hội đồng có thể hiểu nhầm điều gì?

**Ví dụ như cho người 10 tuổi:** Nếu em đếm số lần bạn đá bóng vào gôn thành công trong 24 giờ qua, em biết kết quả chơi bóng, nhưng chưa chắc biết lá thư mời đá bóng đã tới tay bạn ấy theo đường nào.

**Giải thích đúng kỹ thuật:** `getSubscriptionDeliverySummary(...)` không đọc `raw_events`, cũng không đọc `execution_event`. Nó lấy subscription để biết `botId`, đọc `signals` của bot trong 24 giờ gần nhất, rồi dùng `SignalMetricsCalculator.deriveReturn(...) > 0` để tính `success`; phần còn lại là `failure`, còn `lastDeliveryAt` là `max(generatedTimestamp)`. Nếu có failure thì nó chỉ gắn `E_DELIVERY_FAILURE`. Vì vậy snapshot này giống một chỉ báo kết quả tín hiệu gần đây hơn là chứng cứ giao vận end-to-end tới executor hay sàn.

**Câu chốt khi bảo vệ:** `delivery-summary` hiện là heuristic cấp sản phẩm, không phải bằng chứng pháp y rằng từng signal đã đi hết đường vận chuyển và khớp lệnh thành công.

### ERD 149 — Vì sao forensic theo `correlation_id` lại đọc `raw_events` theo `sequence_no ASC`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi điều tra một ca sự cố, tại sao repository theo `correlation_id` lại sắp tăng dần theo `sequence_no` thay vì mới nhất trước?

**Ví dụ như cho người 10 tuổi:** Khi xem lại chuyện gì đã xảy ra trong một buổi cãi nhau, em cần nghe từ câu đầu đến câu cuối. Nếu ai cũng kể từ đoạn cuối trước, em rất dễ hiểu sai ai nói gì trước.

**Giải thích đúng kỹ thuật:** `SpringDataRawEventRepository.findByCorrelationId(...)` truy vấn `raw_events` với `WHERE correlation_id = :correlationId ORDER BY sequence_no ASC`. Điều này tối ưu cho forensic: cùng một correlation nên được kể lại theo trình tự phát sinh của chuỗi sự kiện, không phải theo kiểu “mới nhất đập vào mắt trước”. Khác với page log thông thường vốn ưu tiên `received_at DESC`, forensic correlation cần giữ được quan hệ nhân quả càng nguyên vẹn càng tốt để đối chiếu ingest, ack, executor event hay error trong đúng thứ tự.

**Câu chốt khi bảo vệ:** Log xem nhanh thích newest-first; forensic theo `correlation_id` lại cần oldest-first để giữ mạch nguyên nhân-kết quả.

### ERD 150 — Vì sao chart equity vừa dùng “last wins” cho trùng timestamp, vừa lấy `first/min/max/last` cho từng bucket?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có phải backend đang “bóp méo” đường equity khi resample để vẽ nhanh hơn không?

**Ví dụ như cho người 10 tuổi:** Nếu trong cùng một phút em viết lại số tiền trong ví nhiều lần, tờ giấy cuối cùng của phút đó nên là con số mới nhất. Nhưng nếu muốn kể cả ngày hôm nay lên xuống thế nào, em vẫn nên nhớ lúc bắt đầu, lúc thấp nhất, lúc cao nhất và lúc kết thúc.

**Giải thích đúng kỹ thuật:** `normalizeDashboardEquitySeries(...)` lọc điểm hợp lệ, sort tăng dần và gọi `appendDistinctPoint(...)`; nếu trùng timestamp thì điểm mới nhất ghi đè điểm cuối cùng, tức `last wins`. Sau đó `resampleDashboardEquitySeries(...)` bucket theo range (`1D=1h`, `7D/1W=4h`, `30D/1M=1d`, `ALL=30d`) và `appendBucketShape(...)` lấy `first/min/max/last` của từng bucket. Mục tiêu không phải giữ mọi điểm, mà giữ bao hình biến động chính để chart nhẹ hơn nhưng vẫn không đánh mất đỉnh, đáy và điểm kết phiên.

**Câu chốt khi bảo vệ:** Marcus nén chart theo hướng giữ hình dáng quan trọng, không giữ từng mẫu thô; `last wins` sửa trùng timestamp, còn `first/min/max/last` giữ khung dao động.

### Sơ đồ ERD 38 — Marcus có nhiều lớp idempotency, nhưng mỗi lớp chặn một kiểu trùng khác nhau

```mermaid
flowchart LR
  A["HTTP bot request"] --> B["BotSignatureInterceptor"]
  B --> C["Redis idem:sig:apiKey:signature\nTTL 60s"]
  B --> D["HMAC(timestamp + body)"]
  D --> E["CaptureSignalUseCase"]
  E --> F["signals unique theo signalId"]
  G["WebSocket executor frame"] --> H["JpaRawEventPersistenceAdapter"]
  H --> I["raw_events unique theo\n(botId, idempotencyKey)"]
  G --> J["SyncExecutionEventUseCase"]
  J --> K["execution_event unique theo eventId"]
```

### Sơ đồ ERD 39 — Handshake executor là hai bước: HTTP upgrade giữ token, frame đầu tiên chứng minh quyền dùng token đó

```mermaid
flowchart LR
  A["HTTP Upgrade\nAuthorization: Bearer wsToken"] --> B["ExecutorHandshakeInterceptor"]
  B --> C["session.attributes.wsToken"]
  C --> D["frame type=handshake\nbotId + timestamp + payload + signature"]
  D --> E["ExecutorWebSocketHandler.handleHandshake"]
  E --> F["fresh <= 300s"]
  E --> G["HMAC(botId|timestamp|base64(payload), key=wsToken)"]
  E --> H["findActiveByBotIdAndWsToken(botId, wsToken)"]
  H --> I["sessionRegistry.register\nwsToken, botId, subscriptionId"]
  I --> J["subscriptions.executor_connected = true"]
  I --> K["Redis online TTL 30s"]
  K --> L["ack handshake ok"]
```

### Sơ đồ ERD 40 — `EventHistory` và `Recovery` cùng nói về một `signal_id`, nhưng đọc hai kho khác nhau

```mermaid
flowchart LR
  A["signalId"] --> B["GET /api/executor/events"]
  A --> C["POST /api/executor/recovery"]
  B --> D["ExecutionEventPort.countBySignalId"]
  B --> E["findBySignalIdAndSequenceRange\nfromSequence..toSequence"]
  E --> F["event log window\nsequence asc"]
  C --> G["ExecutionStatePort.getState"]
  G --> H["snapshot lastSequence\nsignal/order/position/closedAt"]
  H --> I["UNKNOWN/NONE nếu thiếu state"]
```

### Sơ đồ ERD 41 — `raw_events` và `execution_event` dùng hai trục thứ tự khác nhau

```mermaid
flowchart LR
  A["incoming envelopes"] --> B["raw_events"]
  B --> C["sequence_no theo botId\nserver cấp"]
  B --> D["received_at DESC\ncho monitoring/logs"]
  E["validated executor lifecycle"] --> F["execution_event"]
  F --> G["sequence theo signalId\nlocal/state-machine cấp"]
  F --> H["signal_id + sequence ASC\ncho replay/history"]
  C -. khác mục đích .-> G
```

### Sơ đồ ERD 42 — Session registry giữ một wsToken một phiên, nhưng một bot vẫn phát tới nhiều wsToken

```mermaid
flowchart LR
  A["wsToken A"] --> B["session 1"]
  C["wsToken B"] --> D["session 2"]
  E["botId = bot-x"] --> F["wsTokensByBotId = {A,B}"]
  B --> G["subscriptionId A"]
  D --> H["subscriptionId B"]
  F --> I["broadcastToBot(bot-x)"]
  I --> B
  I --> D
  J["new session with wsToken A"] --> K["evict old session A"]
```

### ERD 151 — Vì sao Marcus phải có nhiều lớp idempotency thay vì một lớp chống trùng duy nhất?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Đã có chống trùng rồi thì sao còn thêm lớp khác, như `signature`, `signalId`, `idempotencyKey`, `eventId`?

**Ví dụ như cho người 10 tuổi:** Ở cổng trường có người so vé vào cổng, vào lớp có cô điểm danh, nộp bài có số báo danh, còn gửi bài online có mã file riêng. Mỗi chỗ chặn một kiểu nhầm khác nhau, nên không thể dùng đúng một con dấu cho mọi cửa.

**Giải thích đúng kỹ thuật:** Marcus không có “một idempotency thần kỳ”. `BotSignatureInterceptor` chặn HTTP request ký trùng trong cửa sổ 60 giây bằng Redis key `idem:sig:apiKey:signature`. `CaptureSignalUseCase` lại chặn duplicate business signal bằng `signalRepository.existsBySignalId(...)`. Với WebSocket executor, `JpaRawEventPersistenceAdapter` dedupe theo `(botId, idempotencyKey)` ở `raw_events`, còn `ExecutionEventAdapter` dedupe theo `eventId` trong `execution_event`. Bốn lớp này bảo vệ bốn mặt khác nhau: chống replay request, chống sinh hai signal business, chống lưu trùng envelope raw và chống lưu trùng event state-machine.

**Câu chốt khi bảo vệ:** Marcus chống trùng theo từng biên giới hệ thống; mỗi khóa idempotency bảo vệ một loại “bản sao” khác nhau.

### ERD 152 — Vì sao `raw_events` dedupe theo `(botId, idempotencyKey)` thay vì chỉ theo `eventId`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu envelope đã có `eventId`, tại sao adapter raw event còn bám vào `botId + idempotencyKey`?

**Ví dụ như cho người 10 tuổi:** Hai lớp khác nhau có thể cùng đặt tên “bài số 1”, nhưng nếu đi kèm tên lớp thì cô mới biết đó có phải cùng một bài nộp lại hay không.

**Giải thích đúng kỹ thuật:** `SpringDataRawEventRepository.findByBotIdAndIdempotencyKey(...)` là lookup dedupe chính của `JpaRawEventPersistenceAdapter.save(...)`. `RawEventEntity` cũng cho thấy `eventId`, `botId`, `idempotencyKey`, `correlationId` là bốn field khác vai trò. Ở tầng raw envelope, mục tiêu là không lưu lại cùng một thông điệp đã được bot/executor gửi lại cho cùng bot đó, nên `botId + idempotencyKey` là cặp bám sát transport retry hơn. `eventId` vẫn hữu ích cho tra cứu và forensic, nhưng không phải khóa duy nhất duy nhất cho mọi luồng raw event.

**Câu chốt khi bảo vệ:** Ở `raw_events`, Marcus chống trùng theo ngữ cảnh gửi lại của một bot, không gom hết mọi ý nghĩa vào `eventId`.

### ERD 153 — Vì sao `raw_events.sequence_no` phải do server cấp theo từng `botId`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu client đã có thứ tự nội bộ, tại sao backend còn tự cấp `sequence_no` cho `raw_events`?

**Ví dụ như cho người 10 tuổi:** Dù học sinh có đánh số trang bài của mình, cô giáo vẫn đóng dấu giờ nhận bài của riêng cô để khi bài đến lộn xộn vẫn biết theo thứ tự cô đã nhận.

**Giải thích đúng kỹ thuật:** `JpaRawEventPersistenceAdapter.save(...)` gọi `getNextSequence(rawEvent.getBotId())`, mà repository lấy `MAX(sequenceNo)` theo `botId` rồi cộng tiếp. `RawEventEntity.sequenceNo` được mô tả là số thứ tự đơn điệu theo bot, do server gán khi persist. Lý do là `raw_events` cần một trục ordering thống nhất ở phía backend cho replay, projection catch-up và forensic, kể cả khi envelope đến lệch thời gian, retry hoặc qua nhiều phiên WebSocket khác nhau. Nếu tin hoàn toàn vào thứ tự do client gửi, backend sẽ khó có chuẩn chung để xếp log raw.

**Câu chốt khi bảo vệ:** `raw_events.sequence_no` là đồng hồ của backend cho từng bot, không phải bản sao mù quáng của thứ tự phía client.

### ERD 154 — Vì sao `sourceConnId` sống ở `raw_events` chứ không sống ở `execution_state`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu session nào gửi event cũng quan trọng, tại sao backend không giữ `sourceConnId` ngay trong state hiện tại?

**Ví dụ như cho người 10 tuổi:** Nhật ký lớp cần biết tờ giấy nào được nộp từ cửa sổ nào, còn bảng điểm cuối kỳ chỉ cần biết em đang đậu hay rớt, không cần giữ mã cửa sổ của từng lần nộp.

**Giải thích đúng kỹ thuật:** `RawEventEntity.sourceConnId` tồn tại để biết message raw đi vào từ session nào; comment trong entity còn nói nó giúp route `replay-response` và `audit-push` đúng executor. Ngược lại `ExecutionStateEntity` chỉ giữ `signalState`, `orderState`, `positionState`, `lastSequence`, `lastEventTime`, `closedAt`. Projection state là câu trả lời “hiện signal đang ở đâu”, không phải nhật ký transport. Nếu nhồi `sourceConnId` vào state, mỗi lần reconnect sẽ ghi đè một chi tiết transport tạm thời lên snapshot nghiệp vụ dài hạn.

**Câu chốt khi bảo vệ:** `sourceConnId` là metadata của đường vận chuyển, nên nằm ở event log raw chứ không nên làm bẩn projection state.

### ERD 155 — Vì sao handshake executor phải kiểm tra cả `Bearer wsToken` lẫn chữ ký HMAC trong frame đầu tiên?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Chỉ cần `Authorization: Bearer wsToken` khi upgrade WebSocket có đủ chưa?

**Ví dụ như cho người 10 tuổi:** Cầm chìa khóa mở cửa mới chỉ chứng minh em mở được cửa. Khi đã vào lớp, cô còn muốn em đọc đúng mật khẩu hôm nay để biết em thật sự hiểu mình đang đại diện cho lớp nào.

**Giải thích đúng kỹ thuật:** `ExecutorHandshakeInterceptor` chỉ lấy `wsToken` từ header Bearer và đặt vào `session.attributes`. Việc xác thực mạnh hơn diễn ra ở `ExecutorWebSocketHandler.handleHandshake(...)`: frame `handshake` phải có `botId`, `timestamp`, `signature`, `payload`; timestamp phải còn tươi trong 300 giây; chữ ký phải khớp `HMAC(botId|timestamp|base64(payload), key=wsToken)`. Nghĩa là HTTP upgrade chứng minh client cầm token, còn frame đầu tiên chứng minh client biết cách dùng token để ký đúng nội dung giao thức đang tuyên bố.

**Câu chốt khi bảo vệ:** Marcus không coi mở được socket là đủ; client còn phải ký đúng handshake frame bằng chính `wsToken` đó.

### ERD 156 — Vì sao lookup handshake là `findActiveByBotIdAndWsToken(botId, wsToken)` chứ không tra `wsToken` một mình?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `wsToken` đã là bí mật, tại sao backend vẫn buộc handshake nêu rõ `botId` và khớp với subscription `ACTIVE`?

**Ví dụ như cho người 10 tuổi:** Một chiếc thẻ ra vào có thể mở được tủ của lớp A, nhưng nếu em đứng trước tủ lớp B thì cô vẫn bắt em nói rõ em đang mở tủ nào để tránh lấy nhầm đồ của lớp khác.

**Giải thích đúng kỹ thuật:** Sau khi xác minh chữ ký, `ExecutorWebSocketHandler` gọi `userSubscriptionPersistencePort.findActiveByBotIdAndWsToken(botId, wsToken)`. Adapter hiện tại lấy các subscription `ACTIVE` của bot rồi lọc `wsToken` trùng. Cặp điều kiện này gắn token với đúng bot và đúng lifecycle subscription đang còn hiệu lực. Nếu chỉ dựa vào `wsToken`, backend khó chứng minh client đang vào đúng stream của bot nào; nếu chỉ dựa vào `botId`, lại mất liên kết với quyền sở hữu subscription cụ thể.

**Câu chốt khi bảo vệ:** Handshake phải chốt cả “token nào” và “đang đại diện bot nào”; thiếu một vế thì ownership chưa đủ chặt.

### ERD 157 — Vì sao “một `wsToken` một session” không mâu thuẫn với việc broadcast một bot tới nhiều executor?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nghe như Marcus vừa nói chỉ cho một phiên trên mỗi token, vừa nói một bot có thể phát cho nhiều người. Hai điều này có đập nhau không?

**Ví dụ như cho người 10 tuổi:** Mỗi vé xem phim chỉ cho một ghế ngồi, nhưng cùng một bộ phim vẫn có thể chiếu cho cả rạp đầy người vì mỗi người có vé riêng của mình.

**Giải thích đúng kỹ thuật:** `ExecutorSessionRegistry` giữ primary map `wsToken -> active session`, và invariant rõ là một token mới sẽ evict session cũ cùng token. Nhưng secondary index `wsTokensByBotId` lại là `botId -> Set<wsToken>`. Vì vậy một bot có thể có nhiều subscriber/executor khác nhau cùng lúc, miễn mỗi subscription dùng một `wsToken` riêng. `broadcastToBot(botId, frame)` phát qua toàn bộ set token của bot đó, còn chính sách single-session chỉ ngăn hai tiến trình cùng tranh một token.

**Câu chốt khi bảo vệ:** Marcus giới hạn theo token, không giới hạn theo bot; một bot nhiều subscriber là hợp lệ, còn một token nhiều tiến trình thì không.

### ERD 158 — Vì sao `executor_connected` trong `subscriptions` có thể khác với online TTL trong Redis?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu subscription đã `executor_connected = true`, sao monitoring vẫn có thể không xem đó là online khỏe mạnh?

**Ví dụ như cho người 10 tuổi:** Danh sách lớp ghi bạn đã vào phòng thi, nhưng cô giám thị vẫn cần thấy bạn còn ngồi trong phòng và vẫn giơ tay điểm danh đúng giờ. Có tên trong sổ chưa chắc là đang tỉnh táo ở hiện tại.

**Giải thích đúng kỹ thuật:** Khi handshake/subscribe thành công, backend gọi `markExecutorConnected(subscriptionId, true)` trên `subscriptions`, tức persist một dấu vết lifecycle rằng subscription này đã từng/đang có executor nối. Đồng thời `ExecutorWebSocketHandler` còn `markOnline(wsToken, 30)` vào `ExecutorOnlineStatusPort`, và heartbeat tiếp tục refresh TTL. Vì vậy persisted flag và realtime online marker phục vụ hai câu hỏi khác nhau: “subscription này có executor gắn vào không?” và “token này có đang sống ở thời điểm bây giờ không?”. Chúng có thể lệch tạm thời khi reconnect, timeout hoặc close chưa đồng bộ.

**Câu chốt khi bảo vệ:** `executor_connected` là dấu vết lifecycle bền hơn; Redis TTL là nhịp tim realtime, nên hai giá trị không bắt buộc trùng mọi thời điểm.

### ERD 159 — Vì sao `EventHistory` phân trang theo cửa sổ `sequence`, còn `Recovery` chỉ trả snapshot cuối?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao Marcus không để cả hai endpoint cùng trả event log, hoặc cùng trả state snapshot cho đơn giản?

**Ví dụ như cho người 10 tuổi:** Khi xem lại một trận đấu, có lúc em cần băng ghi hình từng phút; lúc khác em chỉ cần biết hiện tỷ số là bao nhiêu để tiếp tục chơi. Hai nhu cầu khác nhau nên không thể dùng đúng một tờ giấy.

**Giải thích đúng kỹ thuật:** `EventHistoryController` đọc `ExecutionEventPort.countBySignalId(...)` rồi `findBySignalIdAndSequenceRange(signalId, fromSequence, toSequence)` để trả một cửa sổ event log kèm `hasMore`. `ExecutorRecoveryController` thì chỉ gọi `ExecutionStatePort.getState(signalId)` và map ra `lastSequence`, `signalState`, `orderState`, `positionState`, `closedAt`. History phục vụ replay/forensic theo log; Recovery phục vụ bootstrap lại local state nhanh mà không cần kéo cả dòng lịch sử trừ khi thật sự cần.

**Câu chốt khi bảo vệ:** `EventHistory` bán nhật ký; `Recovery` bán ảnh chụp trạng thái cuối — giống `log` và `snapshot`, không phải hai tên cho cùng một thứ.

### ERD 160 — Vì sao signal lạ trong `Recovery` trả `UNKNOWN/NONE` thay vì 404?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend chưa có state cho `signalId`, tại sao không báo “không tìm thấy” thật dứt khoát?

**Ví dụ như cho người 10 tuổi:** Nếu em hỏi cô “bài số 7 của em đang ở đâu?”, cô có thể trả “cô chưa thấy bài đó, tạm coi như chưa bắt đầu” để em còn biết đường nộp lại, thay vì chỉ đóng cửa không trả lời gì.

**Giải thích đúng kỹ thuật:** `ExecutorRecoveryController` duyệt từng `signalId`; nếu `executionStatePort.getState(signalId)` rỗng, nó build `SignalRecoveryInfo` với `lastSequence = 0`, `signalState = "UNKNOWN"`, `orderState = "NONE"`, `positionState = "NONE"`. Đây là một hợp đồng recovery chịu lỗi: local executor có thể dùng phản hồi đó như tín hiệu “backend chưa có snapshot hữu ích” và quyết định resync/replay tiếp, thay vì coi cả request là thất bại. Với recovery, khả năng tiếp tục bootstrap quan trọng hơn việc dựng lỗi HTTP cứng cho từng signal lạ.

**Câu chốt khi bảo vệ:** `UNKNOWN/NONE` là câu trả lời có thể hành động được cho recovery; 404 chỉ mô tả lỗi mà không giúp local biết nên bootstrap thế nào tiếp.

### ERD 161 — Vì sao `EventHistory` cho phép 200 rỗng thay vì 404 khi chưa có event?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu một `signalId` chưa có event nào, vì sao endpoint lịch sử vẫn trả `200 OK` với `events=[]`?

**Ví dụ như cho người 10 tuổi:** Hỏi cô thủ thư “quyển sổ này có trang nào chưa?” thì cô có thể mở ra cho em xem sổ đang trống, thay vì bảo “sổ không tồn tại” làm em không biết là chưa ghi hay tìm nhầm.

**Giải thích đúng kỹ thuật:** `EventHistoryController` trước hết gọi `countBySignalId(signalId)`. Nếu tổng bằng 0, nó vẫn trả `EventHistoryResponse` với `events = []`, `totalCount = 0`, `fromSequence`, `toSequence` và `hasMore = false`. Test `EventHistoryControllerTest` cũng khóa hành vi này. Đây là thiết kế read API kiểu cửa sổ: “lịch sử hiện rỗng” vẫn là một kết quả hợp lệ để client xử lý nhất quán, thay vì ép client phân biệt quá nhiều loại lỗi chỉ để biết chưa có event nào.

**Câu chốt khi bảo vệ:** Với `EventHistory`, “chưa có event” là trạng thái dữ liệu hợp lệ, không nhất thiết là lỗi resource.

### ERD 162 — Vì sao `buildRawPayload(signal)` thử lấy payload gốc từ `raw_events`, rồi mới fallback sang field của `signals`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao read model signal detail không chỉ đọc trực tiếp từ bảng `signals` cho đơn giản?

**Ví dụ như cho người 10 tuổi:** Nếu còn giữ được bức thư gốc mẹ viết thì em đọc thư gốc sẽ đầy đủ hơn. Nếu làm mất thư, em vẫn có thể chép lại ý chính từ cuốn sổ tay để người khác hiểu được đại ý.

**Giải thích đúng kỹ thuật:** `PortfolioReadAdapter.buildRawPayload(signal)` trước tiên thử `springDataRawEventRepository.findByEventId(signal.getSignalId())`; nếu có raw event và có payload, nó dùng payload đó. Nếu không, nó tự dựng một map fallback từ các field đã persist trong `signals` như `signalId`, `botId`, `action`, `entry`, `stopLoss`, `takeProfit`, `metadata`, `policies`. Điều này cho thấy read model signal detail ưu tiên giữ lại envelope/raw intent gốc nếu truy ra được, nhưng không phụ thuộc tuyệt đối vào việc raw payload luôn sẵn sàng hoặc luôn cùng khóa lookup.

**Câu chốt khi bảo vệ:** Marcus ưu tiên trả nguyên payload gốc khi có thể, nhưng vẫn giữ đường fallback từ `signals` để trang detail không chết vì thiếu raw envelope.

### Sơ đồ ERD 43 — SQLite local executor có một “xương sống snapshot” và bốn bảng phụ cho log, outbox và recovery

```mermaid
flowchart LR
  A["execution_signals\n1 row / signal_id\nsnapshot + intent"] --> B["execution_events\nappend-only local log"]
  A --> C["execution_acks\nACK outbox -> backend"]
  A --> D["outbound_execution_events\nexecution_event outbox -> backend"]
  A --> E["recovery_state\nbootstrap_sequence"]
  B -. immutable history .-> D
  B -. replay source .-> E
  A --> F["execution_phase\nPERSISTED / SUBMISSION_UNKNOWN /\nCONFIRMED / TERMINAL"]
```

### Sơ đồ ERD 44 — Signal từ WebSocket được persist trước, rồi mới execute và commit một transaction xác nhận

```mermaid
flowchart LR
  A["signal frame"] --> B["engine._persist_received_signal"]
  B --> C["execution_signals\nrow mới phase=PERSISTED"]
  C --> D["executor.execute_signal(...)"]
  D --> E{"kết quả"}
  E -->|live uncertain| F["phase=SUBMISSION_UNKNOWN"]
  E -->|confirmed| G["confirm_execution_and_queue_events(...)"]
  G --> H["update execution_signals"]
  G --> I["insert execution_events"]
  G --> J["insert outbound_execution_events"]
  E -->|terminal failure| K["phase=TERMINAL / signal REJECTED"]
```

### Sơ đồ ERD 45 — Inbound `execution_event` từ backend đi qua local state engine rồi sinh `execution_ack` theo chiều ngược lại

```mermaid
flowchart LR
  A["backend execution_event"] --> B["ExecutionEventTransport"]
  B --> C["ExecutionStateEngine.process_event"]
  C --> D["duplicate? late? sequence? transition?"]
  D --> E["store execution_events"]
  E --> F["update execution_signals snapshot"]
  C --> G["ACK OK / ERROR"]
  G --> H["execution_acks"]
  H --> I["ws_client send execution_ack"]
  I --> J["backend execution_ack"]
  J --> K["delete execution_acks row khi delivered"]
```

### Sơ đồ ERD 46 — Recovery local executor là pipeline 5 pha, không phải một lệnh replay đơn

```mermaid
flowchart LR
  A["BOOTSTRAP\nchọn signal cần cứu"] --> B["PULL_HISTORY\nfetch backend event history"]
  B --> C["persist execution_events cục bộ"]
  C --> D["REPLAY\nreset snapshot rồi apply lại"]
  D --> E["EXCHANGE_SYNC\nbù event tổng hợp từ sàn"]
  E --> F["set recovery_state.bootstrap_sequence"]
  F --> G["COMPLETE"]
  G --> H["resume pending execution intents"]
  H --> I["flush outbound_execution_events"]
```

### Sơ đồ ERD 47 — Sweeper và exchange reconcile tạo synthetic events để vá lịch sử cục bộ, không chỉ sửa snapshot im lặng

```mermaid
flowchart LR
  A["deadline / exchange reality"] --> B["engine sweep or reconcile"]
  B --> C["create synthetic event\nstable_backend_event_id(...)"]
  C --> D["execution_events"]
  D --> E["replay/state engine hoặc requeue outbound"]
  B --> F["update execution_signals ngay\ncancel/close để fail closed"]
  C --> G["outbound_execution_events\nnếu cần gửi backend"]
```

### ERD 163 — Vì sao `execution_signals` không phải bản sao dư thừa của `execution_events`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu local đã có log `execution_events`, tại sao còn cần bảng `execution_signals` với trạng thái hiện tại?

**Ví dụ như cho người 10 tuổi:** Một cuốn nhật ký ghi từng bước em làm bài, còn tờ giấy ở góc bàn ghi “bài này đang làm dở hay đã xong”. Nhật ký giúp điều tra lại, còn tờ giấy giúp nhìn một cái là biết phải làm gì tiếp.

**Giải thích đúng kỹ thuật:** `execution_events` là append-only local log với `event_id`, `signal_id`, `sequence`, `event_type`, `payload`, `received_at`, và unique `(signal_id, sequence)`. `execution_signals` lại là snapshot hiện tại trên từng `signal_id`, giữ `signal_state`, `order_state`, `position_state`, `last_sequence`, `closed_at`, cùng nhiều field intent như `order_id`, `order_symbol`, `protection_status`, `entry_client_order_id`, `execution_phase`. Recovery manager replay từ `execution_events`, nhưng runtime nóng, sweeper, reconciliation và pending-intent resume đều cần đọc snapshot nhanh từ `execution_signals`.

**Câu chốt khi bảo vệ:** `execution_events` kể lịch sử; `execution_signals` cho local biết “bây giờ phải làm gì tiếp” mà không quét cả log.

### ERD 164 — Vì sao local phải có `execution_phase` riêng bên cạnh `signal_state/order_state/position_state`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Ba cột state đã nhiều rồi, tại sao còn thêm `execution_phase` như `PERSISTED`, `SUBMISSION_UNKNOWN`, `CONFIRMED`, `TERMINAL`?

**Ví dụ như cho người 10 tuổi:** Biết trận đấu đang 1-0 chưa nói lên việc trọng tài đã thổi còi xác nhận hay bóng vừa sút mà chưa ai chắc đã vào lưới. Có lúc kết quả trận và mức chắc chắn của thông tin là hai chuyện khác nhau.

**Giải thích đúng kỹ thuật:** `signal_state/order_state/position_state` mô tả business lifecycle của signal–order–position. `execution_phase` lại mô tả độ chắc chắn của intent local: vừa persist, đang nghi ngờ sàn đã nhận nhưng response mất (`SUBMISSION_UNKNOWN`), đã xác nhận xong (`CONFIRMED`), hay đã chốt hẳn (`TERMINAL`). `engine.py` dùng phase này để quyết định có được chạy generic exchange sync hay phải đi qua reconcile bằng `clientOrderId`, và `get_pending_execution_signals()` cũng lọc theo phase này để resume an toàn sau crash.

**Câu chốt khi bảo vệ:** `execution_phase` không kể trạng thái thị trường; nó kể local đang chắc đến đâu về ý định đã gửi ra ngoài.

### ERD 165 — Vì sao `execution_events` vừa unique theo `event_id`, vừa unique theo `(signal_id, sequence)`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Một khóa duy nhất chưa đủ sao, tại sao SQLite còn giữ thêm ràng buộc cặp `signal_id + sequence`?

**Ví dụ như cho người 10 tuổi:** Một bài kiểm tra có mã bài riêng, nhưng trong cuốn vở của em trang 5 cũng không thể xuất hiện hai lần. Một khóa nhận diện người viết, khóa kia giữ trật tự câu chuyện.

**Giải thích đúng kỹ thuật:** `execution_events` có `event_id TEXT NOT NULL UNIQUE` và thêm `UNIQUE(signal_id, sequence)`. `event_id` chặn việc cùng một event envelope bị gửi lại nguyên xi. Cặp `(signal_id, sequence)` lại bảo vệ invariant state-machine rằng với một signal, sequence chỉ có thể có một bước hợp lệ duy nhất ở vị trí đó. Nếu chỉ giữ `event_id`, cùng một signal vẫn có thể bị nhét hai event khác ID nhưng cùng sequence, làm replay không còn quyết định được thứ tự thật.

**Câu chốt khi bảo vệ:** `event_id` chống bản sao của event; `(signal_id, sequence)` chống méo timeline của một signal.

### ERD 166 — Vì sao `execution_acks` và `outbound_execution_events` phải là hai bảng khác nhau?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Cả hai đều là “thứ còn phải gửi về backend”, sao không gom chung một outbox?

**Ví dụ như cho người 10 tuổi:** Một chồng giấy là “đã nhận bài của cô, cần ký xác nhận”, chồng kia là “nhật ký kết quả phải gửi lại cho cô”. Cả hai đều chờ gửi đi, nhưng mục đích và nội dung hoàn toàn khác nhau.

**Giải thích đúng kỹ thuật:** `execution_acks` chứa phản hồi transport cho inbound `execution_event`: `event_id`, `signal_id`, `status`, `error_code`, `error_message`, `delivery_attempts`. `outbound_execution_events` lại chứa các event local cần phát ngược lên backend khi local phát hiện sự thật từ sàn hoặc synthetic reconciliation, với `sequence`, `event_type`, `payload`, `exchange_time`. ACK xác nhận đã nhận/đã từ chối; outbound execution event là dữ liệu trạng thái mới cần backend đồng bộ. Gom chung sẽ làm lẫn semantics và retry policy.

**Câu chốt khi bảo vệ:** Một bảng nói “tôi đã nghe anh”; bảng kia nói “tôi có thông tin mới cho anh”.

### ERD 167 — Vì sao `execution_acks` bị xóa sau khi giao thành công, còn `execution_events` thì không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu ACK cũng quan trọng, tại sao local lại xóa row ACK sau khi backend nhận?

**Ví dụ như cho người 10 tuổi:** Phiếu xác nhận giao thư xong có thể bỏ đi sau khi hai bên đều biết thư đã tới. Nhưng nội dung bức thư thật thì vẫn phải giữ trong hồ sơ.

**Giải thích đúng kỹ thuật:** `mark_ack_delivered(event_id)` xóa row khỏi `execution_acks`, vì ACK outbox chỉ là công việc pending cần retry cho đến lúc hoàn tất. Ngược lại `execution_events` là local immutable log, làm nguồn replay, forensic và thậm chí làm nền để `requeue_outbound_execution_events(...)` dựng lại outbound rows nếu outbox bị mất. Do đó ACK rows là technical work queue ngắn hạn; event log mới là bằng chứng dài hạn.

**Câu chốt khi bảo vệ:** ACK delivered là công việc đã xong nên có thể xóa; event log là lịch sử nghiệp vụ nên phải giữ.

### ERD 168 — Vì sao `confirm_execution_and_queue_events(...)` phải cập nhật snapshot, event log và outbound outbox trong cùng một transaction?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao local không update `execution_signals` trước, rồi sau đó insert log và outbox từng bước cho dễ?

**Ví dụ như cho người 10 tuổi:** Nếu em vừa sửa điểm tổng kết trên bảng mà quên chưa ghi vào sổ và quên chưa gửi giấy báo cho phụ huynh, hôm sau ai nhìn vào cũng hiểu sai chuyện thật đã xảy ra.

**Giải thích đúng kỹ thuật:** `LocalExecutionStore.confirm_execution_and_queue_events(...)` mở transaction, update `execution_signals`, rồi `INSERT OR IGNORE` vào `execution_events` và `outbound_execution_events`, cuối cùng mới commit. Nếu một bước thất bại thì rollback. Đây là invariant rất quan trọng: snapshot local chỉ được phép nhảy sang trạng thái “đã confirm” khi lịch sử cục bộ và hàng chờ gửi backend cũng đã phản ánh cùng sự thật đó. Nếu tách transaction, crash đúng giữa chừng sẽ tạo snapshot mồ côi không còn log/outbox đi kèm.

**Câu chốt khi bảo vệ:** Local chỉ được quyền “tin là đã xong” khi snapshot, log và outbox cùng đổi trạng thái nguyên tử.

### ERD 169 — Vì sao `recovery_state` chỉ lưu `bootstrap_sequence` thay vì snapshot đầy đủ?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có bảng recovery riêng, sao không lưu luôn `signal_state/order_state/position_state` vào đó cho đủ?

**Ví dụ như cho người 10 tuổi:** Trong góc vở, em chỉ cần đánh dấu “đã học tới trang 12”. Em không cần chép lại nguyên cả bài học vào chỗ đánh dấu trang đó.

**Giải thích đúng kỹ thuật:** `recovery_state` rất tối giản: `signal_id` là PK, thêm `bootstrap_sequence` và `recovered_at`. Snapshot nghiệp vụ thật đã sống ở `execution_signals`; lịch sử thật ở `execution_events`. Bảng recovery chỉ lưu watermark cho lần bootstrap gần nhất, không cố nhân bản thêm một snapshot thứ ba. Thiết kế này giảm rủi ro drift giữa nhiều nguồn current-state và giữ recovery marker đúng vai trò: nhớ lần local đã khôi phục tới đâu, chứ không trở thành thêm một projection cạnh tranh.

**Câu chốt khi bảo vệ:** `recovery_state` là bookmark, không phải bản sao thứ ba của state machine.

### ERD 170 — Vì sao pha `PULL_HISTORY` phải persist event vào SQLite trước, rồi mới `REPLAY`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao recovery manager không fetch từ backend xong apply thẳng vào state engine cho nhanh?

**Ví dụ như cho người 10 tuổi:** Muốn dựng lại câu chuyện từ camera, em nên tải video về ổ cứng trước rồi mới xem và tua lại, thay vì vừa xem livestream vừa cố sửa sổ tay. Nếu mạng đứt giữa chừng, em vẫn còn bản đã tải.

**Giải thích đúng kỹ thuật:** `_pull_history_phase(...)` gọi `fetch_history_func(signal_id, from_sequence=...)`, sort event, rồi `store_event(event)` vào `execution_events`. Chỉ sau đó `_replay_phase(...)` mới reset snapshot và `replay_event(...)` theo page. Cách tách hai pha giúp local có bản log bền trong SQLite trước, chịu crash tốt hơn và cho phép replay nhiều lần nếu cần sửa logic state machine. Nó cũng khiến recovery idempotent hơn: dữ liệu lịch sử đã nằm trong store ngay cả khi replay bị lỗi giữa chừng.

**Câu chốt khi bảo vệ:** Marcus recovery ưu tiên “đã chép lịch sử về local” trước khi “diễn lại lịch sử đó”.

### ERD 171 — Vì sao `REPLAY` reset snapshot về đầu thay vì replay chồng lên state hiện có?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu local đã có snapshot trong `execution_signals`, tại sao recovery còn xóa logic hiện tại về trạng thái đầu rồi replay lại?

**Ví dụ như cho người 10 tuổi:** Khi nghi ngờ đáp án tổng kết bị cộng sai, em nên lấy lại bảng đáp án rồi chấm từ đầu, thay vì cộng đè tiếp lên con số đang có.

**Giải thích đúng kỹ thuật:** `_replay_phase(...)` lấy page event đầu tiên để tính `initial_last_sequence = first_event.sequence - 1`, rồi `update_signal_state(...)` đưa signal về `ACCEPTED / NONE / NONE` với last sequence khởi đầu trước khi áp lại từng event. Điều này biến replay thành phép dựng lại quyết định được từ event log, không bị ảnh hưởng bởi snapshot có thể đã stale hoặc bị write dở ở lần chạy trước. Test `test_recovery_replays_zero_based_backend_sequence` còn khóa chuyện sequence backend có thể bắt đầu từ 0.

**Câu chốt khi bảo vệ:** Recovery đúng nghĩa là rebuild từ log; nếu replay chồng lên snapshot cũ thì local chỉ đang vá tạm, chưa thật sự tái dựng.

### ERD 172 — Vì sao generic exchange sync bị bỏ qua khi `execution_phase` còn là `PERSISTED` hoặc `SUBMISSION_UNKNOWN`?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu local chưa chắc điều gì đang xảy ra, sao không sync thẳng với sàn cho nhanh?

**Ví dụ như cho người 10 tuổi:** Nếu em mới ghi vào giấy “có thể đã nộp bài nhưng chưa chắc”, cô giáo không nên lấy đại một bài trên bàn rồi gắn luôn là của em chỉ vì tên môn học giống nhau.

**Giải thích đúng kỹ thuật:** `engine.py` cố ý skip generic exchange sync cho phase `PERSISTED` và `SUBMISSION_UNKNOWN`. Comment trong code nói rõ: pending intent phải được reconcile bằng stable `clientOrderId` trong `_default_signal_handler`, vì sync kiểu symbol/position chung có thể gắn nhầm vị thế của signal khác vào intent chưa xác nhận này. Đây là một trust-boundary tinh tế: khi chưa chắc order nào thuộc signal nào, local phải bám vào identity hẹp hơn thay vì nhìn bề mặt position/symbol.

**Câu chốt khi bảo vệ:** Khi intent còn mơ hồ, Marcus sync theo identity hẹp (`clientOrderId`), không sync theo bề mặt rộng (`symbol/position`) dễ gắn nhầm.

### ERD 173 — Vì sao `get_pending_execution_signals()` lọc cả phase lẫn trạng thái đóng/mở?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Muốn resume signal dở dang thì chỉ cần nhìn `execution_phase` là đủ chưa?

**Ví dụ như cho người 10 tuổi:** Muốn biết bài nào phải làm tiếp, em không chỉ nhìn nhãn “đang làm dở” mà còn phải loại những bài đã nộp rồi hoặc đã được gạch “không làm nữa”.

**Giải thích đúng kỹ thuật:** Query `get_pending_execution_signals()` lấy các row `execution_phase IN ('PERSISTED', 'SUBMISSION_UNKNOWN')` và đồng thời loại `signal_state IN ('REJECTED', 'CLOSED')`. Nó còn yêu cầu dấu hiệu thực chất như có `order_symbol`, `order_id`, hoặc `order_state IN ('PLACED','FILLED')`, hoặc `position_state IN ('OPENED','UPDATING')`. Nghĩa là local không resume chỉ vì phase nói “pending”, mà còn đòi evidence rằng signal này thật sự còn ý nghĩa vận hành. Đây là một bộ lọc chống revive nhầm những intent đã chết logic.

**Câu chốt khi bảo vệ:** Pending-intent resume của Marcus là giao giữa phase và evidence runtime, không phải chỉ một cờ boolean.

### ERD 174 — Vì sao synthetic exchange-sync event dùng `stable_backend_event_id(...)` thay vì random UUID?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Local tự tạo event tổng hợp thì random UUID cho nhanh có sao không?

**Ví dụ như cho người 10 tuổi:** Nếu mỗi lần em nhớ ra cùng một việc cũ mà lại đặt một mã giấy nhớ mới, cô giáo sẽ tưởng em vừa nộp thêm nhiều việc khác nhau. Mã ổn định giúp cô biết đó vẫn là cùng một sự việc.

**Giải thích đúng kỹ thuật:** `stable_backend_event_id(*parts)` dùng `uuid5` trên namespace cố định. `execution.py._create_synthetic_event(...)` ghép `"exchange-sync"`, `signal_id`, `event_type.value`, và chữ ký payload để sinh `event_id` quyết định được. Nhờ đó, cùng một reconciliation fact nếu được tạo lại sau reconnect/recovery sẽ ra cùng ID, giúp local và backend dedupe ổn định hơn. Nếu dùng UUID ngẫu nhiên, một sự thật cũ có thể biến thành nhiều synthetic event khác nhau chỉ vì client khởi động lại.

**Câu chốt khi bảo vệ:** Synthetic event của Marcus phải định danh theo nội dung, không theo lần sinh ra, để recovery không tự nhân bản lịch sử giả.

### ERD 175 — Vì sao sweeper vừa append synthetic event, vừa update snapshot local ngay?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu sweeper đã ghi event `CANCEL` hoặc `FORCED_CLOSE` vào log, sao còn phải sửa `execution_signals` trực tiếp?

**Ví dụ như cho người 10 tuổi:** Khi chuông báo cháy reo, em vừa ghi biên bản “đã sơ tán”, vừa thật sự kéo cả lớp ra ngoài ngay. Không ai chờ biên bản được đọc lại rồi mới chạy.

**Giải thích đúng kỹ thuật:** Trong `_deadline_sweeper_loop`, local gọi `append_sweeper_event(...)` để để lại audit trail vào `execution_events`, nhưng ngay sau đó còn `update_signal_state(...)` sang `order_state="CANCELED"` hoặc `position_state="CLOSED"` và `closed_at=utcnow()`. Đây là fail-closed local safety: snapshot hiện tại phải phản ánh ngay rằng signal không còn được phép tiếp tục, kể cả trước khi có vòng replay hay sync khác. Event log giữ chứng cứ; snapshot giữ chốt chặn vận hành tức thời.

**Câu chốt khi bảo vệ:** Sweeper của Marcus vừa phải để lại dấu vết, vừa phải khóa trạng thái ngay để local không tiếp tục hành động như chưa có gì xảy ra.

### ERD 176 — Vì sao replay recovery dùng pagination thay vì nạp toàn bộ event của một signal vào RAM?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Một signal thường đâu quá nhiều event, tại sao recovery manager vẫn chia page?

**Ví dụ như cho người 10 tuổi:** Dù quyển truyện chưa chắc dày, em vẫn đọc từng chương thay vì xé hết ra trải đầy bàn. Cách đó ít rối hơn và không phụ thuộc vào việc hôm nay truyện dày bao nhiêu.

**Giải thích đúng kỹ thuật:** `ExecutionRecoveryManager` có `_replay_page_size`, và `_replay_phase(...)` gọi `get_events_for_signal(signal_id, from_sequence=next_sequence, limit=self._replay_page_size)` nhiều vòng. Test `test_recovery_replay_uses_pagination` còn ép page size = 2 để khóa hành vi này. Pagination giúp recovery không giả định event history luôn nhỏ, giảm áp lực bộ nhớ, và khiến cùng một cơ chế có thể áp dụng cho cả signal ít event lẫn signal có chuỗi sync/synthetic event dài hơn dự kiến.

**Câu chốt khi bảo vệ:** Replay page-by-page là lựa chọn biên an toàn; Marcus không muốn correctness phụ thuộc vào việc lịch sử “thường ngắn”.

### ERD 177 — Vì sao recovery phải xử lý đúng sequence bắt đầu từ 0 của backend?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Sequence 0 hay 1 có quan trọng đến mức cần test riêng không?

**Ví dụ như cho người 10 tuổi:** Nếu trò chơi bắt đầu từ ô số 0 mà em cứ nghĩ ô đầu là số 1, mọi bước đếm sau đó sẽ lệch một ô dù em không làm sai động tác nào khác.

**Giải thích đúng kỹ thuật:** Backend execution history trong repo này dùng sequence zero-based cho event đầu tiên. Vì vậy `_replay_phase(...)` không reset bừa `last_sequence = 0`, mà lấy `first_event.sequence - 1` để tính điểm khởi đầu. Test `test_recovery_replays_zero_based_backend_sequence` xác nhận chuỗi `SIGNAL_ACCEPTED -> ORDER_PLACED -> ORDER_FILLED -> POSITION_OPENED` với sequence `0..3` phải replay ra `last_sequence == 3` và trạng thái cuối đúng. Sai lệch một đơn vị ở đây sẽ phá mọi validate kế tiếp.

**Câu chốt khi bảo vệ:** Với state machine có validate sequence nghiêm, lệch gốc `0` thành `1` là lỗi logic thật, không phải chi tiết trình bày.

## Phụ lục HMAC đào sâu — trust boundary và xác thực

### ERD 178 — HMAC ở REST bot API thực sự chứng minh điều gì, và không chứng minh điều gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Khi backend chấp nhận `X-Bot-Api-Key`, `X-Timestamp`, `X-Signature`, ta được bảo đảm điều gì và tuyệt đối không nên suy diễn thêm điều gì?

**Ví dụ như cho người 10 tuổi:** Giống như bưu điện kiểm tra thư có đúng con dấu của người gửi thật, có bị bóc sửa giữa đường không, và có phải thư mới viết gần đây không. Nhưng bưu điện không thể vì thế mà kết luận nội dung trong thư là ý tưởng hay.

**Giải thích đúng kỹ thuật:** Ở REST bot path, SDK tạo HMAC-SHA256 trên `timestamp + "\n" + body` rồi backend tự tính lại bằng encrypted bot secret lấy theo API key. Nếu khớp, backend chỉ chứng minh được ba thứ: request đến từ bên biết secret, nội dung body không bị thay đổi trên đường, và timestamp còn nằm trong cửa sổ hợp lệ. Nó không chứng minh chiến lược tốt, không chứng minh trader nên tin bot, và cũng không tự động kéo quyền thực thi về backend. HMAC ở đây là xác thực nguồn gửi vào Marcus, không phải giấy chứng nhận “alpha đúng”.

**Câu chốt khi bảo vệ:** HMAC của bot API chứng minh danh tính kỹ thuật và tính toàn vẹn request, không chứng minh chất lượng quyết định giao dịch.

### ERD 179 — Vì sao executor hiện tại không tự verify bot secret trên từng signal live?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Có đúng là Local Executor không tự xác thực “đây là bot gốc ký” trên từng signal WebSocket không?

**Ví dụ như cho người 10 tuổi:** Em nhận bài tập từ cô giáo qua nhóm lớp. Em biết mình đang nói chuyện đúng nhóm lớp thật, nhưng tờ bài tập đó không còn mang chữ ký riêng của bạn lớp trưởng ở mỗi lần gửi nữa.

**Giải thích đúng kỹ thuật:** Đúng. Ở code hiện tại, frame `signal` backend gửi xuống do `SignalFrameBuilder` tạo chỉ chứa business payload như `signal_id`, `bot_id`, `symbol`, `action`, `policies`..., chứ không có trường chữ ký creator để executor tự kiểm lại bằng bot secret. Phía local `ws_client` cũng chỉ decode envelope rồi chuyển payload sang `_handle_signal`; nó không recompute HMAC kiểu REST cho từng signal. Vì vậy executor không end-to-end verify bot author trên từng frame live. Nó xác thực kênh WebSocket với backend, rồi trust backend là nơi đã verify bot ở ingress REST trước đó.

**Câu chốt khi bảo vệ:** Hiện tại Marcus là mô hình xác thực hai chặng: bot ký tới backend, còn executor tin backend qua kênh WebSocket đã xác thực.

### ERD 180 — Vậy executor đang thật sự tin cái gì khi nhận signal?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu không verify bot secret trên từng signal, Local Executor đang dựa vào những bằng chứng nào để dám nhận lệnh?

**Ví dụ như cho người 10 tuổi:** Em không nhìn thấy chữ ký của tác giả trên từng trang, nhưng em chỉ mở cửa khi người trước cổng có thẻ đúng, nói đúng mật khẩu ngày hôm nay, và tên trên danh sách lớp cũng khớp.

**Giải thích đúng kỹ thuật:** Local executor đang tin ba lớp control-plane. Thứ nhất, HTTP upgrade phải mang `Authorization: Bearer <wsToken>` thì `ExecutorHandshakeInterceptor` mới cho vào. Thứ hai, frame `handshake` đầu tiên phải có `botId`, `timestamp`, `payload`, `signature`, và backend sẽ tự tính lại `HMAC(botId|timestamp|base64(payload), key=wsToken)`. Thứ ba, backend còn lookup subscription `ACTIVE` theo `botId + wsToken`. Sau khi ba lớp này xong, các frame `signal` tiếp theo đi trên kênh đã xác thực đó. Nghĩa là executor đang tin backend-routing channel, không phải verify lại creator-origin cho từng signal.

**Câu chốt khi bảo vệ:** Executor tin credential của subscription và handshake của kênh, chứ không cầm bot secret để kiểm từng signal.

### ERD 181 — Handshake HMAC bằng `wsToken` chứng minh gì, và không chứng minh gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nhiều người nghe “có HMAC ở handshake” rồi tưởng mọi thứ đã an toàn tuyệt đối; điều đó đúng tới đâu?

**Ví dụ như cho người 10 tuổi:** Người gõ cửa đã chứng minh mình biết mật khẩu hôm nay và không đến quá muộn. Nhưng điều đó chưa chứng minh nội dung mọi câu chuyện nói sau khi vào nhà đều do tác giả ban đầu viết.

**Giải thích đúng kỹ thuật:** Handshake HMAC bằng `wsToken` chỉ chứng minh client mở socket biết token của subscription, payload handshake chưa bị sửa, và timestamp còn tươi trong cửa sổ 300 giây. Nó còn được ràng thêm với `botId + wsToken` active subscription. Tuy nhiên, bằng chứng đó chỉ áp cho control-plane của kết nối. Nó không chứng minh mọi frame `signal` sau đó có creator signature độc lập, không chứng minh bot secret, và cũng không thay thế logic kiểm soát rủi ro của executor. Nói cách khác, handshake xác thực người vào kênh, chứ không biến mọi dữ liệu trong kênh thành end-to-end creator-signed.

**Câu chốt khi bảo vệ:** HMAC của handshake bảo vệ việc mở kênh, không phải đóng vai chữ ký tác giả cho từng signal live.

### ERD 182 — Nếu `wsToken` bị lộ thì kịch bản xấu nhất là gì?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu ai đó lấy được `wsToken`, hậu quả thực tế là gì và điều gì chưa bị ảnh hưởng ngay?

**Ví dụ như cho người 10 tuổi:** Ai cầm được vé vào lớp có thể giả làm người nhận thông báo của lớp, nhưng chưa chắc đã lấy được chìa khóa tủ đồ cá nhân của em.

**Giải thích đúng kỹ thuật:** Với `wsToken`, kẻ tấn công có thể mở WebSocket tới backend, ký handshake hợp lệ bằng chính token đó, và nếu `botId + wsToken` map tới subscription active thì có thể giả vai executor của subscription đó ở control-plane. Họ có thể nhận signal, gửi heartbeat, `signal_ack`, `replay-request`, và trong nhánh event-sync còn có thể thử đẩy `execution_event` hoặc `audit-push` dưới session đó. Nhưng `wsToken` tự nó không phải exchange API key, nên chưa đồng nghĩa lấy được quyền đặt lệnh trực tiếp trên sàn. Rủi ro ở đây là mạo danh executor và làm nhiễu điều phối, không phải tự động phá custody của exchange credential.

**Câu chốt khi bảo vệ:** Lộ `wsToken` là lộ danh tính executor-side của subscription, còn lộ exchange key là một tai nạn khác và còn nghiêm trọng hơn.

### ERD 183 — Vì sao backend vẫn là trust anchor thay vì “trustless”?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi “Marcus có trustless không?”, nên trả lời thế nào cho đúng?

**Ví dụ như cho người 10 tuổi:** Nhà trường có camera, danh sách lớp và cổng kiểm tra rất nghiêm. Nhưng em vẫn phải tin thầy cô ở văn phòng không tự ý đổi thông báo trước khi phát xuống lớp.

**Giải thích đúng kỹ thuật:** Marcus nên được mô tả là `non-custodial` ở exchange credential boundary, không phải `trustless`. Backend là nơi verify HMAC của bot, persist signal, route xuống Kafka/WebSocket và giữ subscription mapping. Executor hiện không có creator signature độc lập để tự bác bỏ một signal nếu backend bị sai hoặc bị chỉnh sửa ở bên trong platform boundary. Vì vậy backend vẫn là trust anchor của control-plane: nó là nơi local tin rằng “signal này đã được xác thực và định tuyến hợp lệ”. Điều Marcus giảm là custody tập trung của exchange key, chứ chưa loại bỏ hoàn toàn nhu cầu tin backend.

**Câu chốt khi bảo vệ:** Marcus giảm trust ở chỗ giữ exchange key, nhưng chưa loại bỏ trust vào backend như một control-plane authority.

### ERD 184 — Tại sao không dùng ngay HMAC bot secret để executor verify end-to-end?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nghe có vẻ đơn giản: bot đã có HMAC rồi, sao không gửi nguyên chữ ký đó cho executor tự verify luôn?

**Ví dụ như cho người 10 tuổi:** Muốn kiểm tra chữ ký bí mật của bố, em phải biết luôn bí mật mà bố dùng để ký. Nhưng nếu em biết bí mật đó, em cũng tự giả chữ ký của bố được.

**Giải thích đúng kỹ thuật:** Đây là hạn chế bản chất của HMAC đối xứng. Muốn executor tự verify HMAC của creator, executor phải biết cùng bot secret. Nhưng nếu trader-side executor biết raw bot secret, họ cũng có thể tự tạo request trông như chính creator gửi lên backend. Điều đó phá vỡ boundary giữa developer credential và trader runtime, đồng thời làm bot secret lan sang vùng không nên có nó. Vì vậy HMAC rất hợp cho bot -> backend khi backend là verifier được tin cậy, nhưng không phù hợp cho bài toán “executor verify creator độc lập mà không được biết secret”.

**Câu chốt khi bảo vệ:** HMAC là khóa đối xứng; bên nào verify được thì về bản chất cũng có năng lực giả mạo cùng loại chữ ký đó.

### ERD 185 — Nếu muốn executor verify creator thật sự, kiến trúc nào hợp lý hơn?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vậy nếu muốn end-to-end creator verification ở phía trader mà vẫn không lộ bot secret, hướng thiết kế nào hợp lý hơn?

**Ví dụ như cho người 10 tuổi:** Thay vì cho cả lớp biết con dấu bí mật của cô, cô cầm bút riêng để ký. Cả lớp chỉ cần biết mẫu chữ ký công khai để nhận ra đúng là cô ký, nhưng không ai từ đó ký giả như cô được.

**Giải thích đúng kỹ thuật:** Nếu muốn executor tự verify creator-origin mà không cầm shared secret, kiến trúc phù hợp hơn là chữ ký bất đối xứng: creator giữ private key để ký từng signal, còn backend và executor chỉ cần public key để verify. Khi đó trader-side có thể kiểm tra chữ ký mà không có khả năng giả làm creator. Repo hiện tại chưa triển khai mô hình này; nó đang dùng HMAC cho bot REST ingress và HMAC riêng bằng `wsToken` cho executor handshake. Vì vậy câu trả lời trung thực là: có thể thiết kế khác, nhưng đó là một upgrade kiến trúc, không phải thứ hiện đã có trong code.

**Câu chốt khi bảo vệ:** Muốn executor verify creator độc lập mà không lộ secret, ta thường phải đi sang chữ ký bất đối xứng chứ không còn là HMAC thuần nữa.

### ERD 186 — Vì sao local không verify `handshake-ack` bằng chữ ký server?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao local chỉ kiểm `status` và `ack_type` của ACK handshake, thay vì còn đòi backend ký phản hồi?

**Ví dụ như cho người 10 tuổi:** Sau khi em mở được cuộc gọi video với đúng cô giáo, cô chỉ cần nói “được rồi, vào lớp đi” là em hiểu. Cô không cần ký thêm một tờ giấy thứ hai ngay trong cuộc gọi đó.

**Giải thích đúng kỹ thuật:** Ở local side, `_is_valid_handshake_ack(...)` chỉ kiểm `status` thuộc nhóm thành công và `ack_type` thuộc nhóm hợp lệ như `handshake`, `subscribe`, `session_ready`... ACK này không có chữ ký server riêng. Lý do thực tế là client đã ở trên connection vừa được backend chấp nhận sau bước bearer + handshake HMAC. Tuy nhiên, điều đó cũng cho thấy current design đang trust server/channel rather than server-signed receipt. Nếu bị hỏi vặn, câu đúng là: local không có proof mật mã độc lập cho ACK; nó dựa vào ngữ cảnh của kết nối đã xác thực.

**Câu chốt khi bảo vệ:** ACK handshake hiện là bằng chứng theo ngữ cảnh kết nối, chưa phải biên nhận có chữ ký số riêng của server.

### ERD 187 — Clock skew ở REST bot HMAC và ở WebSocket handshake khác nhau thế nào?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu hội đồng hỏi “lệch đồng hồ bao nhiêu thì chết?” hoặc “hai đường xác thực có dùng cùng cửa sổ thời gian không?”, nên trả lời ra sao?

**Ví dụ như cho người 10 tuổi:** Một cửa chỉ nhận vé trong vòng 1 phút, còn cửa khác cho 5 phút vì thủ tục vào lớp lâu hơn. Cả hai đều ghét vé quá cũ, nhưng độ nghiêm không hoàn toàn giống nhau.

**Giải thích đúng kỹ thuật:** Hai đường hiện không dùng cùng một freshness window. REST bot path ở `BotSignatureInterceptor` dùng `marcus.security.bot-signature.max-skew-ms`, mặc định 60.000 ms. Còn WebSocket handshake của executor kiểm `Instant.parse(timestamp)` rồi chấp nhận lệch tối đa 300 giây. Đây là lựa chọn có chủ ý: REST publish signal thường cần chặt hơn, còn handshake có thêm độ trễ connect/network. Vì vậy nếu ai nói “Marcus chỉ có một rule timestamp cho mọi nơi” thì đó là sai; có ít nhất hai cửa sổ khác nhau trong code.

**Câu chốt khi bảo vệ:** REST bot HMAC mặc định chặt khoảng 60 giây, còn WS handshake nới ra 300 giây; đừng gộp chúng thành một rule duy nhất.

### ERD 188 — `RequestCachingFilter`, gzip và raw body ảnh hưởng gì tới HMAC?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Vì sao backend phải cache cả body text lẫn raw bytes, và điều đó liên quan gì tới HMAC?

**Ví dụ như cho người 10 tuổi:** Có lúc em ký vào lá thư đã gấp gọn nguyên trạng, chứ không phải vào bản giấy đã được mở ra, là phẳng lại rồi viết lại sạch đẹp.

**Giải thích đúng kỹ thuật:** Với request JSON thường, backend verify trên chuỗi `timestamp + "\n" + jsonBody`. Nhưng với request có `Content-Encoding: gzip`, backend không ký trên JSON đã giải nén hay đã format lại; nó ký trên `timestamp + "\n" + rawBodyBytes` của chính blob nén đi qua dây. Vì vậy `RequestCachingFilter` và `MultiReadHttpServletRequestWrapper` phải giữ được cả `getBody()` lẫn `getRawBody()` để `BotSignatureInterceptor` chọn đúng dạng verify. Nếu chỉ lấy object JSON rồi serialize lại, chữ ký của upload gzip có thể vỡ dù nội dung ngữ nghĩa giống hệt.

**Câu chốt khi bảo vệ:** Với gzip, thứ được bảo vệ là bytes thật đi trên dây, không phải “ý nghĩa JSON” sau khi backend tự dựng lại.

### ERD 189 — Nếu client và server serialize JSON khác nhau thì chữ ký có hỏng không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Canonical JSON trong SDK là bắt buộc tuyệt đối hay chỉ là cách để giảm contract drift?

**Ví dụ như cho người 10 tuổi:** Hai bạn có thể kể cùng một câu chuyện, nhưng nếu một bạn ký vào bản có dấu chấm phẩy kiểu này rồi lại gửi bản khác có xuống dòng khác, người nhận sẽ thấy chữ ký lệch.

**Giải thích đúng kỹ thuật:** Backend ở REST path đang verify trên body thực tế nó nhận được, không phải trên object JSON đã parse rồi sắp xếp lại theo ý backend. Nghĩa là về lý thuyết, client ngoài SDK vẫn có thể pass nếu nó ký đúng chính bytes nó gửi đi. Tuy nhiên, canonical JSON trong SDK rất quan trọng vì nó tạo ra body ổn định: sort keys, separators compact, `ensure_ascii=True`. Nhờ vậy developer không vô tình ký một serialization rồi lại gửi serialization khác, và test contract giữa Python với Java bớt drift hơn rất nhiều.

**Câu chốt khi bảo vệ:** Canonical JSON không phải “bắt backend hiểu JSON đẹp hơn”; nó giúp bên gửi luôn ký đúng đúng thứ mình thực sự gửi.

### ERD 190 — HMAC có làm Marcus thành “trustless” không?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Một câu hỏi bất ngờ nhưng rất hay là: đã có HMAC ở nhiều chỗ rồi thì vì sao vẫn không nên gọi Marcus là trustless?

**Ví dụ như cho người 10 tuổi:** Nhà có nhiều ổ khóa tốt giúp khó bị người lạ chen vào, nhưng em vẫn phải tin người giữ chìa khóa tổng và người phát thông báo trong nhà.

**Giải thích đúng kỹ thuật:** HMAC chỉ trả lời các câu hỏi kiểu “ai biết secret/token?”, “nội dung có bị sửa không?”, “gói tin còn mới không?”. Nó không thay thế governance, không bảo đảm backend không bao giờ sai, không chứng minh creator có thiện chí, và không cho executor khả năng tự xác minh creator-origin trên từng signal live. Marcus vì thế nên được mô tả là hệ thống có trust boundary rõ và `non-custodial` ở exchange credential boundary. Nó không phải hệ thống trustless kiểu không cần tin control-plane trung tâm. Dùng từ quá mạnh ở đây sẽ bị hội đồng bắt bẻ rất nhanh.

**Câu chốt khi bảo vệ:** HMAC tăng tính xác thực và toàn vẹn, nhưng không tự biến Marcus thành một hệ thống không cần tin ai.

### Sơ đồ ERD 48 — Hai lớp HMAC khác nhau và khoảng trống end-to-end tới executor

```mermaid
flowchart LR
  A["Creator + SDK<br/>apiKey + bot secret"] -->| "POST /api/v1/signals<br/>X-Bot-Api-Key + X-Timestamp + X-Signature" | B["Backend ingress<br/>BotSignatureInterceptor"]
  B -->| "verify HMAC(timestamp + body)" | C["Persist signal + route"]
  D["Trader Local Executor<br/>Bearer wsToken"] -->| "WS upgrade + signed handshake" | E["Backend WS handler<br/>verify HMAC(botId|timestamp|payloadB64, key=wsToken)"]
  C -->| "frame type=signal<br/>business payload only" | F["Executor receives signal"]
  E --> F
  F -.->| "không có bot secret ở local<br/>không tự recompute creator HMAC" | A
```

Lưu ý khi nói trên slide: sơ đồ này cho thấy Marcus đang có hai lớp xác thực khác nhau ở hai cạnh khác nhau. Creator ký để backend tin creator; executor ký handshake để backend tin executor. Nhưng signal live xuống executor hiện không mang creator signature độc lập để local verify end-to-end.

### Sơ đồ ERD 49 — Nếu muốn executor tự verify creator, vì sao HMAC thuần không đủ?

```mermaid
flowchart TD
  subgraph Current["Hiện tại trong repo"]
    A["Creator giữ bot secret"] --> B["Backend verify HMAC bot REST"]
    B --> C["Executor trust backend channel"]
  end

  subgraph BadIdea["Ý tưởng nghe đơn giản nhưng sai boundary"]
    D["Cho executor biết bot secret"] --> E["Executor verify HMAC creator"]
    E --> F["Đổi lại trader-side cũng có thể giả chữ ký creator"]
  end

  subgraph BetterDirection["Nếu muốn end-to-end thực sự"]
    G["Creator giữ private key"] --> H["Ký từng signal"]
    I["Backend + Executor giữ public key"] --> J["Verify mà không biết private key"]
  end
```

Lưu ý khi nói trên slide: HMAC là khóa đối xứng nên bài toán “verify được nhưng không forge được” không giải quyết đẹp bằng HMAC thuần. Nếu hội đồng hỏi sâu, đây là lúc nói rằng muốn end-to-end creator verification độc lập ở trader side thì kiến trúc hợp lý hơn thường là chữ ký bất đối xứng.

## Phụ lục kỹ thuật sâu — raw log, event log, snapshot, ACK và recovery API

### ERD 191 — Vì sao phải có cả raw log, event log, snapshot, ACK và recovery API cùng lúc?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Đây là câu hỏi hệ thống rất hay: tại sao Marcus không chọn một thứ duy nhất, mà lại cần đủ cả raw log, event log, snapshot, ACK và recovery API?

**Ví dụ như cho người 10 tuổi:** Nếu lớp có một buổi tham quan, cô giáo cần nhiều loại giấy khác nhau: camera ghi ai đã đi qua cổng, sổ điểm danh chính thức, bảng “hiện còn ai trên xe”, tin nhắn xác nhận “đã nhận thông báo”, và danh sách để hôm sau ai nghỉ giữa chừng còn biết quay lại từ đâu. Một loại giấy không làm hết việc của bốn loại còn lại.

**Giải thích đúng kỹ thuật:** Năm lớp này trả lời năm câu hỏi khác nhau. `raw_events` trả lời “backend đã nhận những frame runtime nào, từ connection nào, của subscription nào”. `execution_event` trả lời “những state transition semantic nào đã được backend chấp nhận theo sequence và state machine”. `execution_state` trả lời “trạng thái hiện tại của signal này là gì ngay bây giờ”. ACK trả lời “bên gửi có nên xóa khỏi outbox, retry, hay repair”. Recovery API trả lời “sau restart, local nên bootstrap từ frontier hiện tại nào trước khi replay tiếp”. Gộp năm việc vào một bảng hay một API sẽ làm mất forensic, làm chậm bootstrap, hoặc phá flow-control giữa local và backend.

**Câu chốt khi bảo vệ:** Marcus giữ đủ năm lớp vì mỗi lớp trả lời một câu hỏi khác nhau; bỏ bớt là mất một năng lực vận hành thật, không chỉ mất “độ đẹp kiến trúc”.

### ERD 192 — Vì sao raw log không thể bị thay bằng event log?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu đã có `execution_event`, tại sao backend còn phải giữ `raw_events`?

**Ví dụ như cho người 10 tuổi:** Camera cổng trường và sổ điểm danh không giống nhau. Camera cho biết ai đi qua cổng, lúc nào, bằng cửa nào; sổ điểm danh chỉ ghi cuối cùng em có được tính là đã vào lớp hay không.

**Giải thích đúng kỹ thuật:** `raw_events` mang các trường forensic và transport như `bot_id`, `user_subscription_id`, `idempotency_key`, `correlation_id`, `source_conn_id`, `sequence_no`, `received_at`, `processed`, `processed_at`. Nó còn chứa nhiều loại frame runtime như `heartbeat`, `audit-push`, và execution activity log phục vụ operator trail. `execution_event` thì chỉ giữ các semantic transition đã đi qua `SyncExecutionEventUseCase` như `signal.accepted`, `order.placed`, `position.closed`... Nếu chỉ còn `execution_event`, ta mất connection provenance, mất ownership scope cho trader logs, mất non-state runtime evidence, và khó điều tra “socket nào đã gửi cái gì vào lúc nào”.

**Câu chốt khi bảo vệ:** Raw log dùng cho forensic và control-plane evidence; event log dùng cho semantic lifecycle đã được chấp nhận.

### ERD 193 — Vì sao event log không thể bị thay bằng raw log?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Ngược lại, nếu `raw_events` đã rất chi tiết rồi, sao không dựng mọi thứ trực tiếp từ đó?

**Ví dụ như cho người 10 tuổi:** Camera quay cả sân trường, cả tiếng chuông, cả xe buýt, cả người bán hàng. Nhưng muốn biết bài kiểm tra của em tiến từ “đã nộp” sang “đã chấm” tới “đã trả điểm” thì cô giáo vẫn cần một sổ chuyên cho bài kiểm tra đó.

**Giải thích đúng kỹ thuật:** `raw_events` là log runtime hỗn hợp theo góc nhìn transport, không phải semantic event store tối ưu cho state machine của từng signal. Nó có `sequence_no` theo bot, không phải `sequence` theo signal; nó trộn nhiều loại message; và bản thân payload không bảo đảm đã đi qua rule kiểm `OUT_OF_ORDER`, `POSITION_CLOSED`, hay state-transition validation. `execution_event` mới là append-only log chuẩn hóa theo signal, với `event_id`, `signal_id`, `sequence`, `event_type`, `sent_at`, `exchange_time`, `payload`, `created_at`. Chính log này mới phù hợp cho `EventHistoryController`, rebuild snapshot và replay có nghĩa nghiệp vụ.

**Câu chốt khi bảo vệ:** Raw log cho thấy “đã có frame chạy qua”, còn event log cho thấy “transition này đã được backend chấp nhận như một fact nghiệp vụ”.

### ERD 194 — Vì sao snapshot không nên bị thay bằng việc scan toàn bộ event log mỗi lần đọc?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `execution_event` đã là log chuẩn, tại sao còn phải persist `execution_state` dạng snapshot?

**Ví dụ như cho người 10 tuổi:** Em có thể đọc lại toàn bộ nhật ký cả năm để biết hôm nay mình đang học bài nào, nhưng như thế quá chậm. Bảng ghi “bài hiện tại” giúp em vào việc ngay.

**Giải thích đúng kỹ thuật:** `execution_state` là projection current-state theo `signal_id`, giữ `signal_state`, `order_state`, `position_state`, `last_sequence`, `last_event_time`, `closed_at`, `version`, `updated_at`. Nó giúp `ExecutorRecoveryController` trả frontier hiện tại rất nhanh, và giúp mọi chỗ chỉ cần câu trả lời “đang ở đâu rồi” không phải quét lại toàn bộ `execution_event`. Đúng là `SyncExecutionEventUseCase.loadCurrentStateWithRepair(...)` vẫn có khả năng rebuild từ log khi phát hiện snapshot thiếu hoặc drift. Nhưng đó là cơ chế repair, không nên biến thành đường đọc mặc định cho mọi request hay mọi reconnect.

**Câu chốt khi bảo vệ:** Event log là nguồn sự thật để rebuild; snapshot là cửa đọc nhanh để hệ thống bootstrap và phản hồi kịp thời.

### ERD 195 — Vì sao ACK không thể bị thay bằng việc “đợi rồi nhìn DB”?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu backend đã có DB, local có thể cứ gửi event rồi thỉnh thoảng kiểm DB xem đã nhận chưa, vậy cần ACK làm gì?

**Ví dụ như cho người 10 tuổi:** Khi em đưa bài cho cô, em cần nghe “cô nhận rồi” hoặc “bài này nộp sai thứ tự” ngay lúc đó. Nếu chỉ bảo em vài phút nữa tự ra bảng tin xem có tên mình hay không, em sẽ không biết nên về chỗ, nộp lại hay sửa bài.

**Giải thích đúng kỹ thuật:** ACK là flow-control thời gian thực giữa sender và receiver. Với `signal_ack`, backend biết frame signal đã được local persist an toàn trước khi coi delivery thành công. Với `execution_ack`, local biết backend đã accept event hay trả lỗi như `OUT_OF_ORDER`, `POSITION_CLOSED`, `INVALID_STATE`. Ở local `engine.py`, chỉ khi ACK `status=OK` thì outbox `outbound_execution_events` mới được xóa; nếu gặp `OUT_OF_ORDER`, local còn `requeue_outbound_execution_events(...)` từ sequence backend yêu cầu. Nếu bỏ ACK và chỉ “nhìn DB sau”, local không biết khi nào nên delete, retry hay repair.

**Câu chốt khi bảo vệ:** ACK không chỉ báo “đã thấy”; nó báo sender phải tiếp tục, dừng, xóa hay phát lại theo nhánh nào.

### ERD 196 — Vì sao recovery API không thể bị thay bằng event-history API?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Backend đã có `GET /api/executor/events`, tại sao còn cần `POST /api/executor/recovery`?

**Ví dụ như cho người 10 tuổi:** Khi em quay lại lớp sau giờ ra chơi, em muốn cô nói ngay “em đang ở bài 12, mở trang 35”, chứ không muốn phải mượn vở từ đầu buổi rồi tự đọc từng trang để tìm xem lớp đang ở đâu.

**Giải thích đúng kỹ thuật:** Hai API phục vụ hai mục tiêu khác nhau. `EventHistoryController` trả một cửa sổ log theo `signalId`, `fromSequence`, `limit`, kèm `hasMore`; nó hợp cho replay/forensic. `ExecutorRecoveryController` lại nhận nhiều `signalIds` và trả thẳng snapshot bootstrap: `lastSequence`, `signalState`, `orderState`, `positionState`, `lastEventTime`, `closedAt`, thậm chí với signal lạ còn trả `UNKNOWN/NONE` thay vì fail whole request. Recovery API tối ưu cho “bắt đầu lại từ frontier nào”, còn history API tối ưu cho “hãy đưa tôi đoạn log này”.

**Câu chốt khi bảo vệ:** History API cho log window; recovery API cho current frontier. Chúng bổ sung nhau, không trùng vai.

### ERD 197 — Vì sao ba lớp lại dùng ba kiểu khóa khác nhau?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `raw_events`, `execution_event` và `execution_state` không dùng chung một khóa identity?

**Ví dụ như cho người 10 tuổi:** Vé vào cổng, mã bài kiểm tra và số ghế hiện tại của em đều nói về em, nhưng mỗi thứ dùng để khóa một việc khác nhau nên không thể ép tất cả thành cùng một mã.

**Giải thích đúng kỹ thuật:** `raw_events` chống trùng ở transport layer bằng `(bot_id, idempotency_key)` và có `sequence_no` theo bot. `execution_event` chống trùng ở semantic event layer bằng `event_id` unique, đồng thời sắp thứ tự theo `(signal_id, sequence)`. `execution_state` lại là một snapshot-row duy nhất theo `signal_id`. Ba kiểu khóa này tương ứng ba invariant khác nhau: dedup của message, ordering của lifecycle event, và identity của current-state row. Nếu ép dùng một kiểu khóa chung, ta sẽ trộn lẫn control-plane dedup với domain-state ordering và làm mờ ranh giới semantic.

**Câu chốt khi bảo vệ:** Mỗi lớp chọn khóa theo invariant của chính nó; dùng một khóa chung cho tất cả sẽ làm hỏng ý nghĩa dữ liệu.

### ERD 198 — Vì sao event log phải immutable còn snapshot lại được phép mutable?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Tại sao `execution_event` được đối xử như fact append-only, còn `execution_state` lại update liên tục?

**Ví dụ như cho người 10 tuổi:** Nhật ký ngày hôm qua không được tẩy xóa, nhưng bảng “hôm nay lớp đang học tới đâu” thì đương nhiên phải thay khi tiết học đổi sang trang mới.

**Giải thích đúng kỹ thuật:** `execution_event` lưu sự kiện đã chấp nhận như các fact lịch sử: một khi `order.filled` đã được persist thì nó phải tồn tại ổn định để replay, forensic và rebuild. `execution_state` ngược lại là projection của hiện tại, nên mỗi event hợp lệ sẽ sửa `signal_state`, `order_state`, `position_state`, `last_sequence`, `closed_at`... Thậm chí nó còn có `@Version`, `updated_at` và cơ chế `upsertState(...)` để repair từ log. Nếu event log mutable, ta mất audit truth. Nếu snapshot immutable, mọi query current-state sẽ phải đi vòng qua lịch sử.

**Câu chốt khi bảo vệ:** Fact lịch sử phải bất biến; ảnh chụp hiện tại phải được phép cập nhật.

### ERD 199 — Vì sao event trùng thường trả ACK `OK` chứ không trả lỗi?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nghe lạ nhưng quan trọng: vì sao `SyncExecutionEventUseCase` gặp `eventId` đã tồn tại lại không coi đó là lỗi?

**Ví dụ như cho người 10 tuổi:** Nếu em đã nộp bài và cô đã nhận rồi, lần em chìa lại cùng đúng tờ bài đó không nên làm cô quát “sai!”. Cô chỉ cần nói “đúng, cô có rồi” để em ngừng chìa nữa.

**Giải thích đúng kỹ thuật:** Ở backend, nhánh duplicate `findByEventId(...)` không trả `ERROR`; nó `reconcilePersistedState(signalId)` rồi trả `OK`. Đây là thiết kế idempotent cho mạng at-least-once: sender có thể retry vì timeout hay reconnect, nhưng một fact đã được accept không nên biến thành failure logic ở lần gửi lại. Nếu duplicate mà trả `ERROR`, local rất khó phân biệt “event từng được chấp nhận rồi” với “event bị từ chối thật”, và outbox có thể retry vô hạn hoặc tạo recovery path sai.

**Câu chốt khi bảo vệ:** Duplicate hợp lệ là một tình huống idempotency, không phải một business failure mới.

### ERD 200 — Vì sao backend còn phải repair snapshot từ event log dù đã có snapshot rồi?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** Nếu `execution_state` đã tồn tại, tại sao `loadCurrentStateWithRepair(...)` còn rebuild từ `execution_event`?

**Ví dụ như cho người 10 tuổi:** Bảng lớp có thể bị ai đó quên cập nhật sau giờ ra chơi. Khi nghi ngờ, cô giáo đọc lại sổ điểm danh chính thức để sửa bảng, chứ không cố chấp tin bảng mãi.

**Giải thích đúng kỹ thuật:** Backend không giả định snapshot luôn hoàn hảo. `SyncExecutionEventUseCase.loadCurrentStateWithRepair(...)` lấy `execution_state` hiện có, rồi đọc toàn bộ `execution_event` của signal để `rebuildState(...)`. Nếu state row thiếu, sai hoặc không còn khớp log, backend `upsertState(rebuiltState)` rồi mới dùng nó làm current truth. Cơ chế này cực quan trọng sau duplicate, partial failure hoặc drift giữa write-path event và projection state. Nói cách khác, snapshot là cache/projection có thể được chữa lại; event log mới là nơi giữ fact để chữa.

**Câu chốt khi bảo vệ:** Marcus không tin mù snapshot; nó luôn giữ khả năng khôi phục snapshot từ log đã chấp nhận.

### ERD 201 — Vì sao hệ thống cần cả thứ tự per-bot và thứ tự per-signal?

**Loại:** Kỹ thuật sâu

**Câu hỏi:** `raw_events.sequence_no` và `execution_event.sequence` khác nhau thế nào, và vì sao cả hai đều cần?

**Ví dụ như cho người 10 tuổi:** Một trường có thứ tự tất cả học sinh bước qua cổng hôm nay, nhưng trong từng nhóm làm bài lại có thứ tự riêng của từng bước giải. Hai kiểu đếm này không thay nhau được.

**Giải thích đúng kỹ thuật:** `raw_events.sequence_no` là số thứ tự backend gán theo bot khi persist raw activity; nó giúp quan sát dòng runtime tổng quát như heartbeat, audit-push, replay-request, execution activity theo một trục arrival/processing. `execution_event.sequence` lại là sequence semantic của lifecycle một signal cụ thể, do local/backend dùng để validate `OUT_OF_ORDER` và rebuild state machine. Một trục nói về “dòng chảy toàn bot”, trục kia nói về “diễn tiến của riêng signal này”. Trộn hai trục sẽ làm mất cả forensic timeline lẫn domain ordering.

**Câu chốt khi bảo vệ:** Per-bot sequence để theo dõi traffic runtime; per-signal sequence để giữ đúng state machine của từng lệnh.

### Sơ đồ ERD 50 — Năm lớp cùng tồn tại vì chúng trả lời năm câu hỏi khác nhau

```mermaid
flowchart LR
  A["Executor frame đến backend"] --> B["raw_events<br/>Ai gửi? từ connection nào?<br/>subscription nào?<br/>đến lúc nào?"]
  B --> C["execution_event<br/>Transition semantic nào<br/>được accept?"]
  C --> D["execution_state<br/>Hiện giờ signal đang ở state nào?"]
  C --> E["execution_ack / signal_ack<br/>Sender nên xóa, retry<br/>hay repair?"]
  D --> F["recovery API<br/>Sau restart local<br/>nên bootstrap từ đâu?"]
  C --> G["event-history API<br/>Nếu cần replay/forensic<br/>hãy kéo cửa sổ log"]
```

Lưu ý khi nói trên slide: câu trả lời ngắn nhất là “mỗi lớp trả lời một câu hỏi vận hành khác nhau”. Nếu hội đồng ép “gộp được không?”, hãy chỉ thẳng là gộp thì hoặc mất forensic, hoặc mất current-state nhanh, hoặc mất flow-control/retry semantics.

### Sơ đồ ERD 51 — Nếu bỏ từng lớp thì hệ thống hỏng ở đâu?

```mermaid
flowchart TD
  A["Bỏ raw log"] --> A1["mất connection provenance<br/>mất operator forensic<br/>mất non-state runtime evidence"]
  B["Bỏ event log"] --> B1["khó replay theo signal<br/>khó rebuild state machine<br/>raw frame không đủ semantic truth"]
  C["Bỏ snapshot"] --> C1["recovery chậm hơn<br/>mọi query current-state phải quét log"]
  D["Bỏ ACK"] --> D1["outbox không biết xóa hay retry<br/>sender không biết lỗi OUT_OF_ORDER"]
  E["Bỏ recovery API"] --> E1["reconnect phải đoán frontier<br/>bootstrap nhiều signal kém hiệu quả"]
```

Lưu ý khi nói trên slide: sơ đồ này rất hợp cho câu hỏi “nếu bỏ đi thì sao?”. Nó giúp chuyển cuộc nói chuyện từ sở thích kiến trúc sang hậu quả vận hành cụ thể.

## Bản đồ nguồn đối chiếu

### Nhóm 1. Bài toán, người dùng và điểm khác biệt của Marcus

- `technical-diagram/technical-specs/01-system-context.md`
- `technical-diagram/technical-specs/02-overall-architecture.md`
- `technical-diagram/technical-specs/03-deployment.md`
- `planning/Chapter4-design.Md`
- `MARCUS_THESIS_DIFFERENTIATION_INSIGHTS.md`

### Nhóm 2. Kiến trúc tổng thể, tác nhân, trust boundary và luồng end-to-end

- `technical-diagram/technical-specs/02-overall-architecture.md`
- `technical-diagram/technical-specs/03-deployment.md`
- `technical-diagram/technical-specs/04-trust-boundary.md`
- `technical-diagram/technical-specs/09-e2e-signal-flow.md`
- `technical-diagram/technical-specs/11-ack-handshake-flow.md`
- `technical-diagram/technical-specs/22-hmac-auth.md`
- `technical-diagram/technical-specs/23-credential-ownership.md`
- `planning/demo-defense-run-of-show.md`
- `planning/demo-coverage-matrix.md`

### Nhóm 3. SDK, Signal Contract, xác thực và backtest upload

- `technical-diagram/technical-specs/05-sdk-design.md`
- `technical-diagram/technical-specs/10-backtest-upload-flow.md`
- `technical-diagram/technical-specs/22-hmac-auth.md`
- `bot-framework-python/ARCHITECTURE.md`
- `bot-framework-python/CONTEXT.md`
- `bot-framework-python/README.md`
- `bot-framework-python/src/quant_signal_sdk/signing.py`
- `bot-framework-python/src/quant_signal_sdk/translator.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/backtest_upload.py`
- `bot-framework-python/tests/test_contract_compatibility_sdk.py`
- `bot-framework-python/tests/test_backtest_upload_client.py`

### Nhóm 4. Backend, persist-first, Kafka, Redis và WebSocket

- `technical-diagram/technical-specs/06-backend-design.md`
- `technical-diagram/technical-specs/08-backend-hexagonal.md`
- `technical-diagram/technical-specs/09-e2e-signal-flow.md`
- `technical-diagram/technical-specs/12-duplicate-idempotency.md`
- `technical-diagram/technical-specs/16-failure-matrix.md`
- `signal-core-backend/ARCHITECTURE_BACKEND.md`
- `signal-core-backend/CONTEXT.md`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/CaptureSignalUseCase.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/BotSignatureInterceptor.java`
- `signal-core-backend/marcus-api/src/test/java/io/marcus/api/websocket/SignalDispatchKafkaConsumerTest.java`
- `signal-core-backend/marcus-application/src/test/java/io/marcus/application/usecase/CaptureSignalUseCaseTest.java`

### Nhóm 5. Local Executor, API key, state, dedup và recovery

- `technical-diagram/technical-specs/07-executor-design.md`
- `technical-diagram/technical-specs/11-ack-handshake-flow.md`
- `technical-diagram/technical-specs/12-duplicate-idempotency.md`
- `technical-diagram/technical-specs/13-crash-recovery.md`
- `technical-diagram/technical-specs/14-websocket-reconnect.md`
- `technical-diagram/technical-specs/15-order-reconciliation.md`
- `technical-diagram/technical-specs/18-executor-state-machine.md`
- `technical-diagram/technical-specs/19-connection-state-machine.md`
- `technical-diagram/technical-specs/21-sqlite-model.md`
- `technical-diagram/technical-specs/23-credential-ownership.md`
- `local-executor-client/ARCHITECTURE.md`
- `local-executor-client/CONTEXT.md`
- `local-executor-client/src/local_executor/ws_client.py`
- `local-executor-client/src/local_executor/local_store.py`
- `local-executor-client/src/local_executor/recovery_manager.py`
- `local-executor-client/tests/test_ws_client.py`
- `local-executor-client/tests/test_execution_events.py`
- `local-executor-client/tests/test_chaos_recovery.py`
- `local-executor-client/tests/test_contract_compatibility.py`

### Nhóm 6. Dữ liệu, ML, backtest, leakage và validation

- `planning/Chapter4-design.Md`
- `MARCUS_THESIS_DIFFERENTIATION_INSIGHTS.md`
- `bot-framework-python/README.md`
- `bot-framework-python/DEVELOPER.md`
- `bot-framework-python/src/quant_signal_sdk/runtime/backtest.py`
- `bot-framework-python/src/quant_signal_sdk/funding_pipeline.py`
- `bot-framework-python/tests/test_backtest_engine.py`
- `bot-framework-python/tests/test_backtest_exports.py`
- `bot-framework-python/tests/test_funding_arbitrage_bot.py`

### Nhóm 7. Giới hạn, phương án thay thế, failure mode và câu hỏi bất ngờ

- `technical-diagram/technical-specs/12-duplicate-idempotency.md`
- `technical-diagram/technical-specs/13-crash-recovery.md`
- `technical-diagram/technical-specs/14-websocket-reconnect.md`
- `technical-diagram/technical-specs/15-order-reconciliation.md`
- `technical-diagram/technical-specs/16-failure-matrix.md`
- `technical-diagram/technical-specs/22-hmac-auth.md`
- `technical-diagram/technical-specs/23-credential-ownership.md`
- `signal-core-backend/ARCHITECTURE_BACKEND.md`
- `local-executor-client/ARCHITECTURE.md`
- `planning/demo-defense-run-of-show.md`

### Phụ lục kỹ thuật sâu — ERD và persistence

- `technical-diagram/technical-specs/06-backend-design.md`
- `technical-diagram/technical-specs/09-e2e-signal-flow.md`
- `technical-diagram/technical-specs/11-ack-handshake-flow.md`
- `technical-diagram/technical-specs/12-duplicate-idempotency.md`
- `technical-diagram/technical-specs/13-crash-recovery.md`
- `technical-diagram/technical-specs/14-websocket-reconnect.md`
- `technical-diagram/technical-specs/15-order-reconciliation.md`
- `technical-diagram/technical-specs/17-signal-state-machine.md`
- `technical-diagram/technical-specs/18-executor-state-machine.md`
- `technical-diagram/technical-specs/19-connection-state-machine.md`
- `technical-diagram/technical-specs/20-domain-model-erd.md`
- `technical-diagram/technical-specs/21-sqlite-model.md`
- `technical-diagram/technical-specs/22-hmac-auth.md`
- `technical-diagram/technical-specs/23-credential-ownership.md`
- `bot-framework-python/src/quant_signal_sdk/models.py`
- `bot-framework-python/src/quant_signal_sdk/client.py`
- `bot-framework-python/src/quant_signal_sdk/_http.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/adapters.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/backtest_upload.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/dry_run.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/sync.py`
- `bot-framework-python/src/quant_signal_sdk/runtime/telemetry.py`
- `local-executor-client/src/local_executor/ws_client.py`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/BotController.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/SignalEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/UserSubscriptionEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/RawEventEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotBacktestRunEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotHistoricalPortfolioEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotHistoricalClosedTradeEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotDryRunPortfolioEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotDryRunPositionEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotDryRunClosedTradeEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotLeaderboardMetricsEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/BotTelemetryEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/UserPortfolioEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/PortfolioAccountEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/PortfolioBalanceHistoryEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/entity/PortfolioAggregateHistoryEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/mapper/UserSubscriptionMapper.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/ExecutorHandshakeInterceptor.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/ExecutorSessionRegistry.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/SignalFrameBuilder.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/SignalDispatchKafkaConsumer.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/ExecutorWebSocketHandler.java`
- `signal-core-backend/marcus-api/src/test/java/io/marcus/api/websocket/ExecutorWebSocketHandshakeIntegrationTest.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/RoutingController.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/SystemController.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/SubscriptionController.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/admin/AdminSystemController.java`
- `signal-core-backend/marcus-api/src/test/java/io/marcus/api/websocket/ExecutorWebSocketConnectionTest.java`
- `signal-core-backend/marcus-api/src/test/java/io/marcus/api/controller/executor/EventHistoryControllerTest.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/executor/AuditPushEventHandler.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/websocket/executor/ExecutorEventEventHandler.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/executor/EventHistoryController.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/executor/EventHistoryResponse.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/executor/ExecutorRecoveryController.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/executor/ExecutorRecoveryRequest.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/controller/executor/ExecutorRecoveryResponse.java`
- `signal-core-backend/marcus-api/src/main/java/io/marcus/api/config/SecurityConfig.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/vo/SignalStatus.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/executor/ExecutionEventPort.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/executor/ExecutionStatePort.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/port/ExecutorOnlineStatusPort.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/port/RawEventPersistencePort.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/port/UserSubscriptionPersistencePort.java`
- `signal-core-backend/marcus-domain/src/main/java/io/marcus/domain/executor/ExecutionState.java`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V1__initial_schema.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V2__signals_metadata_jsonb.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V2__subscription_schema.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V3__execution_event_schema.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V5__raw_events_schema.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V6__create_user_portfolio_table.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V7__add_v2_signals_fields.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V7__bot_telemetry_points.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V9__add_signal_policies.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V10__add_signal_order_columns.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V11__bot_dry_run_state.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V12__bot_backtest_results.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V13__bot_leaderboard_metrics.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V15__portfolio_balance_history.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V16__portfolio_accounts_and_freshness.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V20__fix_subscription_active_uniqueness.sql`
- `signal-core-backend/marcus-infrastructure/src/main/resources/db/migration/V21__scope_raw_executor_events_to_subscription.sql`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/JpaBotBacktestAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/JpaBotDryRunAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/JpaRawEventPersistenceAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/SpringDataLeaderboardMetricsRepository.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/config/BotSignatureWebMvcConfigurer.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/BotSignatureInterceptor.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/BotSecretProvider.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/filter/RequestCachingFilter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/crypto/HmacSignatureValidator.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/SpringDataRawEventRepository.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/SpringDataUserSubscriptionRepository.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/executor/ExecutionStateEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/executor/ExecutionEventEntity.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/RedisBotSubscriberRoutingAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/RedisUserSessionRoutingAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/security/RedisExecutorOnlineStatusAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/cache/RedisCacheInvalidator.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/benchmark/BenchmarkTraceFilter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/messaging/KafkaSignalProducer.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/JpaPortfolioSyncAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/adapter/executor/ExecutionStateAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/adapter/executor/ExecutionEventAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/persistence/JpaUserSubscriptionPersistenceAdapter.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/executor/SyncExecutionEventUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/BalanceSyncUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/GetBotAnalyticsUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/UploadBotBacktestResultUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/SyncBotDryRunUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/SyncBotTelemetryUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/BotHeartbeatUseCase.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/integration/LeaderboardMetricsCalculator.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/integration/BotDiscoveryReadAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/main/java/io/marcus/infrastructure/integration/PortfolioReadAdapter.java`
- `signal-core-backend/marcus-infrastructure/src/test/java/io/marcus/infrastructure/integration/PortfolioReadAdapterTest.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/GetSubscriptionDeliverySummaryUseCase.java`
- `signal-core-backend/marcus-application/src/main/java/io/marcus/application/usecase/ListSystemExecutionLogsUseCase.java`
- `local-executor-client/src/local_executor/execution.py`
- `local-executor-client/src/local_executor/engine.py`
- `local-executor-client/src/local_executor/execution_event_transport.py`
- `local-executor-client/src/local_executor/execution_state_engine.py`
- `local-executor-client/src/local_executor/local_store.py`
- `local-executor-client/src/local_executor/recovery_manager.py`
