# Host pool, application group, workspace
<!-- refs: terms hostpool lb appgroups assignpersonal drain addhost publishapps validation updates -->

Một hệ thống Azure Virtual Desktop được dựng từ bốn khối: **session host**, **host pool**, **application group** và **workspace**. Bài này đi lần lượt từ dưới lên: máy chạy phiên, nhóm máy, thứ được cấp cho người dùng, rồi chỗ người dùng nhìn thấy nó. Sau đó mới đến các thao tác hằng ngày như chia tải, bảo trì, publish ứng dụng và thêm máy.

## 1. Bốn khối tạo nên AVD

Hãy hình dung đường đi của một người dùng: họ mở ứng dụng Remote Desktop, thấy danh sách desktop và app, bấm vào một mục, rồi được đưa vào một máy ảo trên Azure. Mỗi bước trong đường đi đó ứng với một khối.

- **Session host** là máy ảo Windows thật sự chạy phiên làm việc. Trên máy có cài **AVD Agent** và **Boot Loader** để nói chuyện với dịch vụ AVD.
- **Host pool** là một nhóm session host giống nhau: **cùng image, cùng cỡ VM**. Người dùng không chọn máy cụ thể, họ kết nối vào host pool và AVD chọn máy cho họ.
- **Application group** quyết định người dùng được dùng **cái gì** trên host pool đó: cả màn hình desktop, hoặc chỉ vài ứng dụng riêng lẻ. Người dùng được **gán quyền vào application group**, không gán vào host pool.
- **Workspace** là nơi gom các application group lại thành danh sách (feed) mà người dùng nhìn thấy trong client.

![Người dùng được gán vào app group, không gán vào host pool (trừ personal pool). App group phải đăng ký vào workspace thì mới hiện trong client.](diagrams/avd-objects.svg)

Từ cách các khối nối với nhau, ta suy ra được các quy tắc hay ra đề:

| Khối | Quy tắc cần nhớ |
|---|---|
| Session host | Đăng ký vào host pool bằng **registration token**, token có hạn tối đa **27 ngày** (Q8, Q278). |
| Host pool | Mọi máy trong pool dùng chung một image và một OS. Muốn đổi sang Windows 11 thì tạo **host pool mới** (Q50). Metadata của pool nằm ở **một region**. |
| Application group | Có hai loại: **Desktop** (cả màn hình) và **RemoteApp** (từng ứng dụng). Mỗi host pool có **tối đa 1 Desktop app group**, nhưng có thể có nhiều RemoteApp app group. |
| Workspace | App group chỉ đăng ký được vào workspace **cùng location** với host pool (Q53). App group **chưa đăng ký vào workspace thì không ai thấy**, dù đã gán người dùng (Q123). |

<!-- quiz -->
? Đã tạo RemoteApp app group và gán người dùng, nhưng họ không thấy app trong client. Thiếu gì?
- Role Desktop Virtualization Contributor
+ Đăng ký app group vào workspace
- Thêm một host pool
= App group chưa vào workspace thì không hiện trong feed (Q123).
? Một host pool có tối đa bao nhiêu Desktop app group?
+ 1
- 2
- Không giới hạn
= Mỗi host pool có tối đa một Desktop app group, nhưng có thể có nhiều RemoteApp app group.
? Registration token của host pool có hạn tối đa bao lâu?
- 24 giờ
- 7 ngày
+ 27 ngày
= Token đăng ký session host có hạn tối đa 27 ngày (Q8).
<!-- /quiz -->

## 2. Host pool có hai loại: Pooled và Personal

Khi tạo host pool, câu hỏi đầu tiên portal hỏi là **Host pool type**. Có đúng hai lựa chọn, và lựa chọn này quyết định gần như mọi thứ phía sau.

**Pooled (dùng chung).** Nhiều người dùng chia nhau các máy trong pool. Một máy chạy Windows 10/11 **multi-session** (hoặc Windows Server) nên chứa được nhiều phiên cùng lúc. Người dùng không có máy riêng: hôm nay vào máy 1, mai có thể vào máy 3. Vì vậy dữ liệu cá nhân phải nằm ngoài máy, thường là profile FSLogix trên file share. Pooled rẻ vì một máy phục vụ nhiều người.

**Personal (mỗi người một máy).** Mỗi người dùng được gắn với **một máy cố định** và luôn quay lại đúng máy đó. Máy chạy Windows 10/11 Enterprise bình thường, chỉ một phiên. Người dùng có thể cài phần mềm riêng, giữ dữ liệu trên máy, giống một chiếc PC ở văn phòng. Đổi lại chi phí cao vì mỗi người chiếm trọn một VM.

Vì hai loại khác nhau ở chỗ "chia máy" hay "giữ máy", cách AVD đưa người dùng vào máy cũng khác:

- Pool **Pooled** cần **load balancing** để chọn máy nào nhận phiên mới (mục 3), và có **max session limit** để giới hạn số phiên mỗi máy.
- Pool **Personal** không chia tải mà dùng **assignment** (gán máy):
  - **Automatic**: người dùng kết nối lần đầu thì AVD tự gán cho họ một máy còn trống.
  - **Direct**: admin gán sẵn từng người vào từng máy (Q189).

| | **Pooled** | **Personal** |
|---|---|---|
| Người dùng trên một máy | Nhiều người, multi-session | Một người, máy cố định |
| OS thường dùng | Windows 10/11 **multi-session**, Windows Server | Windows 10/11 Enterprise |
| Cách chọn máy | **Load balancing**: breadth-first hoặc depth-first | **Assignment**: Automatic hoặc Direct |
| Max session limit | Có | Không áp dụng (luôn 1) |
| Gán người dùng thẳng vào máy | Không | Có |
| Chi phí | Thấp | Cao |
| Hợp với | Nhân viên văn phòng, công việc giống nhau | Lập trình viên, người cần quyền admin hoặc app riêng |

**Mẹo đọc đề:** thấy "mỗi người dùng cần máy riêng", "cài được phần mềm của mình", "giữ trạng thái máy" thì nghĩ tới **Personal**. Thấy "minimize cost", "nhiều người dùng chung", "multi-session" thì nghĩ tới **Pooled**.

<!-- quiz -->
? Admin muốn gán sẵn từng người dùng vào một VM cố định. Chọn loại pool và assignment nào?
- Pooled, breadth-first
+ Personal, Direct assignment
- Personal, Automatic assignment
= Direct là admin gán sẵn. Automatic là hệ thống gán VM trống khi người dùng kết nối lần đầu.
<!-- /quiz -->

## 3. Load balancing trong pool Pooled

Trong pool Pooled, mỗi khi có người dùng mới kết nối, AVD phải chọn một máy cho họ. Quy tắc chọn gọi là **load balancing algorithm**, có hai kiểu:

- **Breadth-first** (mặc định): đưa phiên mới vào máy **đang có ít phiên nhất**. Phiên được rải đều lên mọi máy, nên mỗi người dùng có nhiều tài nguyên hơn. Đề gợi ý bằng các cụm như "distribute evenly", "across all session hosts".
- **Depth-first**: đưa phiên mới vào máy **đang có nhiều phiên nhất nhưng chưa chạm max session limit**. Máy này đầy rồi mới sang máy kế tiếp. Nhờ dồn tải, các máy còn lại có thể tắt để tiết kiệm. Đề gợi ý bằng "until the max session limit is reached" hoặc "minimize cost".

Hai ví dụ trong đề:
- 5 host, max session limit 10, depth-first: 5 người dùng đầu tiên đều vào **cùng một máy**. Sức chứa tối đa của pool là 5 × 10 = 50 phiên (Q152).
- Bảng session host có một máy 59 phiên, các máy khác 0 phiên: pool đang dùng **depth-first** (Q221).

Dù dùng kiểu nào, một máy chỉ **nhận phiên mới** khi đủ ba điều kiện: trạng thái **Available**, **drain mode Off**, và **chưa đạt max session limit** (Q28).

**Thử mô phỏng:** bấm thêm người dùng để xem phiên mới vào máy nào theo từng thuật toán. Bấm vào một máy để bật hoặc tắt drain mode.

<!-- widget: lbsim -->

<!-- quiz -->
? 4 host, max session limit 10, depth-first. 3 phiên đầu tiên vào đâu?
- Mỗi phiên một host
+ Cùng một host
- Host có ít phiên nhất
= Depth-first dồn vào host nhiều phiên nhất chưa đạt max (Q152).
? Đề nói "distribute sessions evenly across all session hosts". Chọn thuật toán nào?
+ Breadth-first
- Depth-first
- Persistent
= Breadth-first đưa phiên mới vào host ít phiên nhất, nên phiên được chia đều.
<!-- /quiz -->

## 4. Drain mode: bảo trì mà không làm phiền người dùng

Khi cần cập nhật hay sửa một máy, ta muốn máy đó **ngừng nhận người mới** nhưng không đuổi người đang làm việc ra. Đó chính là **drain mode** (trên portal là *Allow new sessions = No*). Người đang dùng vẫn làm tiếp, người mới được đưa sang máy khác. Khi máy hết phiên thì bảo trì an toàn. Đây là đáp án đúng cho câu "bảo trì không gián đoạn" (Q199).

Các lựa chọn hay bị đưa ra làm bẫy nhưng **không đúng**: bật JIT VM access, khóa (lock) tài nguyên, xóa máy khỏi host pool, đặt auto-shutdown (Q200, Q201, Q210, Q236).

Nếu cần chủ động đăng xuất người dùng sau khi đã báo trước, dùng `Remove-AzWvdUserSession` trong module **Az.DesktopVirtualization** (Q141, Q196).

<!-- quiz -->
? Cần bảo trì một host mà không làm gián đoạn người đang dùng. Làm gì?
- Xóa host khỏi host pool
+ Bật drain mode cho host
- Bật JIT VM access
= Drain mode chặn phiên mới, phiên đang chạy vẫn giữ nguyên (Q199).
<!-- /quiz -->

## 5. Publish ứng dụng qua RemoteApp

Với **Desktop app group**, người dùng thấy cả màn hình Windows. Với **RemoteApp app group**, người dùng chỉ thấy từng ứng dụng, mở ra như chạy trên máy mình. Khi thêm ứng dụng vào RemoteApp app group, ta chọn nguồn của ứng dụng:

- **Start menu** hoặc **File path**: ứng dụng đã cài sẵn trên session host.
- **App attach**: ứng dụng không cài vào máy mà được gắn vào phiên khi người dùng đăng nhập (Q167). Chi tiết ở bài Ứng dụng.

Một số thao tác hay gặp trong đề:
- Đổi tên hiển thị của ứng dụng: `Update-AzWvdApplication -FriendlyName` (Q121).
- Ứng dụng đổi tên file .exe mỗi tháng: xóa rồi tạo lại, bằng `Remove-AzWvdApplication` và `New-AzWvdApplication` (Q131).
- Muốn mỗi phòng ban chỉ thấy ứng dụng của mình **ngay trong phiên desktop**: RemoteApp không giúp được, vì người dùng đang ở trong desktop. Dùng **FSLogix App Masking** để ẩn ứng dụng theo nhóm (Q254).

<!-- quiz -->
? Mỗi phòng ban chỉ được thấy app của mình ngay trong phiên desktop. Dùng gì?
- Mỗi phòng ban một RemoteApp app group
+ FSLogix App Masking
- Mỗi phòng ban một workspace
= App Masking ẩn app theo user/group bên trong phiên desktop (Q254).
<!-- /quiz -->

## 6. Thêm session host vào pool

Một máy ảo chỉ trở thành session host khi nó đăng ký được vào host pool. Quy trình gồm ba bước:

1. Trên host pool, tạo **registration key/token** (trên portal, hoặc bằng `New-AzWvdRegistrationInfo`).
2. Trên máy ảo: nếu là Windows Server thì cài role **RD Session Host** trước (Q291). Sau đó cài **AVD Agent** (nhập token ở bước này) và **Boot Loader**.
3. Máy xuất hiện trong pool và bắt đầu nhận phiên.

Vì agent cần token lúc cài, **không cài sẵn AVD Agent trong image tùy chỉnh**. Trong image chỉ nên cài sẵn những thứ không phụ thuộc pool, như FSLogix, ứng dụng, language pack (Q329).

<!-- quiz -->
? Có nên cài sẵn AVD Agent trong image tùy chỉnh không?
- Có, để tiết kiệm thời gian
+ Không, vì agent cần registration token khi cài
- Có, nếu image đã Sysprep
= Agent và Boot Loader cài khi đăng ký host vào pool, bằng token (Q329).
<!-- /quiz -->

## 7. Nhận bản cập nhật dịch vụ an toàn

Microsoft cập nhật dịch vụ AVD và agent định kỳ. Có hai cách để giảm rủi ro:

- **Validation environment**: đánh dấu một host pool là pool thử nghiệm. Pool này nhận bản cập nhật **trước** các pool khác, nên nếu có lỗi thì phát hiện sớm. Chọn pool **nhỏ** để nếu lỗi thì ít người bị ảnh hưởng (Q163, Q205).
- **Scheduled agent updates**: chọn giờ cài bản cập nhật agent, tối đa **2 maintenance window**. Nếu cài lỗi, agent thử lại tối đa **4 lần** (Q234).

<!-- quiz -->
? Pool nào nên đặt làm validation environment?
+ Một pool nhỏ, để nhận bản cập nhật trước mà ít ảnh hưởng
- Pool lớn nhất, để thử với nhiều người
- Mọi pool cùng lúc
= Validation pool nhận bản cập nhật dịch vụ AVD trước các pool khác (Q163, Q205).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Đã tạo host pool, muốn thêm các VM có sẵn vào pool. Làm gì trước tiên?
@ 8
- Đăng ký resource provider Microsoft.DesktopVirtualization
+ Tạo registration key (token) của host pool
- Tạo workspace mới
- Cài FSLogix lên VM
= Cài AVD Agent trên VM cần **registration token** của host pool (hạn tối đa 27 ngày).
? ARM template có `hostPoolType: Personal`, `personalDesktopAssignmentType: Automatic`. Lần đầu kết nối, người dùng vào host nào?
@ 42
+ Một host còn trống bất kỳ, rồi gắn cố định với host đó
- Host do admin gán trước
- Host ít phiên nhất, mỗi lần một host khác
= **Automatic**: broker chọn host trống rồi gắn cố định. **Direct**: admin gán trước.
? Cho nhóm pilot truy cập desktop của pool 10 VM. Làm gì?
@ 73
- Tạo role definition mới
- Thêm họ vào nhóm Remote Desktop Users trên từng VM
+ Gán role Desktop Virtualization User trên application group
- Thêm họ vào Administrators cục bộ
= Quyền vào AVD = gán **Desktop Virtualization User** trên **app group**.
? User2 thuộc Group2 (được gán Desktop AppGrp1); Group2 là thành viên Group1 (được gán gói app attach). User2 có dùng được app qua desktop không?
@ 107
+ Có, nhờ desktop qua Group2 và app attach qua nhóm lồng Group1
- Không, nhóm lồng không được tính
- Không, phải gán app attach trực tiếp cho user
= Cần **cả hai** điều kiện: được gán desktop và được gán gói app attach; nhóm lồng vẫn được tính.
? RemoteApp App1 (MSI) mỗi tháng có tên .exe mới. Muốn tự động cập nhật mà người dùng vẫn thấy như cũ. Dùng hai cmdlet nào?
@ 131
+ Remove-AzWvdApplication và New-AzWvdApplication
- Update-AzWvdApplication và New-AzWvdApplicationGroup
- New-AzWvdMsixPackage và Update-AzWvdMsixPackage
= `FilePath` không sửa được sau khi tạo, nên xóa app cũ rồi tạo lại **cùng tên** với đường dẫn mới.
? Ứng dụng của RemoteApp group chỉ được có mặt trong phiên người dùng. Chọn application source nào?
@ 167
- Start menu
- File path
+ App attach
- FSLogix Profile Container
= App attach mount gói app khi người dùng đăng nhập và gỡ khi đăng xuất. Start menu/file path dành cho app cài sẵn.
? AppGrp1, AppGrp2, Host1 (pooled), Host2 (personal). Có thể gán User1 cho những gì?
@ 189
- Chỉ AppGrp1 và AppGrp2
+ AppGrp1, AppGrp2 và Host2
- Host1, Host2, AppGrp1, AppGrp2
= Gán user cho **app group**, và cho **session host của personal pool** (direct). Host pooled không gán được.
? Bảo trì Host1: chặn phiên mới nhưng không ngắt phiên đang chạy. Giải pháp "configure Auto-shutdown của VM" có đạt không?
@ 210
- Có
+ Không, phải dùng drain mode
= Auto-shutdown tắt VM và ngắt mọi phiên. **Drain mode** (Allow new sessions = No) mới đúng yêu cầu (Q199).
? Có thể cấu hình load-balancing algorithm cho loại pool nào?
@ 290
+ Chỉ pool Pooled
- Chỉ pool Personal
- Cả Pooled và Personal chạy multi-session
= Breadth/depth-first chỉ có ở **Pooled**. Personal dùng assignment Automatic/Direct, kể cả khi OS multi-session.
? Pool1: 5 host × max 6; Pool2: 3 host × max 5; Pool3: personal 15 host. Tối đa bao nhiêu người đồng thời?
@ 309
- 45
+ 60
- 120
= 30 + 15 + 15 = 60. Personal tính 1 người mỗi host.
? Pool4: pooled, max session limit 7, 5 VM, depth-first. Cần bao nhiêu host đang chạy cho 5 phiên đồng thời?
@ 325
+ 1
- 5
- 2
= Depth-first dồn phiên vào một host tới khi đủ 7, nên 5 phiên chỉ cần 1 host. Tối đa pool = 5 × 7 = 35.
? Cần SH2 dùng image version 0.0.1 (cũ hơn bản mới nhất) trong Pool1, ít công nhất. Làm gì?
@ 253
+ Tạo VM SH2 từ version 0.0.1 rồi thêm vào Pool1 bằng registration token
- Đặt Exclude from latest cho 0.0.2 rồi thêm session host
- Tạo image definition mới chỉ chứa 0.0.1
= Khi tạo VM có thể chọn **đúng version** trong gallery; sau đó cài agent với token để vào pool.
<!-- /quiz -->
