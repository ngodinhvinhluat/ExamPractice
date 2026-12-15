# Chọn dòng VM theo workload và chi phí
<!-- refs: vmsizes sizes gpu quota spot reserved ephemeral disks avset -->

Session host trong AVD là máy ảo Azure, nên câu hỏi "chọn VM nào" xuất hiện ở gần như mọi phần của đề. Cách nghĩ gọn nhất là đi theo năm bước: **người dùng làm việc gì (workload) → dòng VM nào → bao nhiêu vCPU và bao nhiêu máy → loại đĩa nào → trả tiền theo cách nào**. Bài này đi đúng theo thứ tự đó.

## 1. Đọc tên một size VM

Trước khi chọn được, cần đọc được tên size. Tên size của Azure không ngẫu nhiên mà ghép từ nhiều phần, mỗi phần cho biết một đặc điểm. Lấy ví dụ `Standard_D4s_v5`:

- **Chữ cái đầu là family (dòng)**, cho biết máy được thiết kế cho loại việc nào: D là đa dụng, E nhiều RAM, F nhiều CPU, N có GPU, B là loại burstable.
- **Con số ngay sau là số vCPU**: D**4** có 4 vCPU.
- **Các chữ cái nhỏ sau số là tính năng thêm**: **s** là hỗ trợ **Premium SSD**, **a** là CPU AMD, **d** là có đĩa tạm cục bộ. Ví dụ D4**ads** có cả ba.
- **Hậu tố `_v5` là thế hệ phần cứng**. Thế hệ mới thường rẻ hơn trên cùng hiệu năng.

Tên dài hơn như `Standard_NV12ads_A10_v5` đọc cùng cách: dòng NV (GPU đồ họa), 12 vCPU, có a/d/s, dùng card A10, thế hệ 5.

**Mẹo thi:** đề hay ghi "must support premium storage". Lúc đó chỉ chọn size **có chữ s** (Dsv4, Esv5, NVv3…).

<!-- quiz -->
? Đề yêu cầu session host "must support Premium SSD". Size nào dùng được?
- `Standard_D4_v5`
+ `Standard_D4s_v5`
- `Standard_D4a_v4`
= Chữ **s** trong tên size nghĩa là hỗ trợ Premium SSD. Hai size còn lại không có chữ s.
? Trong `Standard_NV12ads_A10_v5`, số 12 cho biết gì?
+ Số vCPU
- Số GB RAM
- Thế hệ phần cứng
= Số đứng sau chữ cái family là số vCPU. Thế hệ nằm ở hậu tố `_v5`.
<!-- /quiz -->

## 2. Chọn dòng VM theo workload

Sau khi đọc được tên, việc chọn dòng chỉ là ghép **loại công việc của người dùng** với **thế mạnh của dòng máy**:

- Người dùng văn phòng (Office, Teams, trình duyệt) cần CPU và RAM cân bằng, nên chọn **D-series**. Đây là lựa chọn mặc định cho đa số pool multi-session.
- Ứng dụng ngốn RAM (nhiều tab, phân tích dữ liệu) cần nhiều RAM trên mỗi vCPU, nên chọn **E-series**.
- Ứng dụng nặng tính toán (build, xử lý số liệu) cần nhiều CPU trên mỗi GB RAM, nên chọn **F-series**.
- Công việc đồ họa (CAD, render, dựng video) cần GPU. Trong nhóm N có hai nhánh: **NV** (Visualization) dành cho hiển thị đồ họa và VDI, còn **NC/ND** (Compute) dành cho tính toán và AI. Đề về VDI gần như luôn chọn **NV**.
- Tải thấp, lúc có lúc không (dev/test, pool ít người) hợp với **B-series**: máy tích **CPU credit** khi rảnh và dùng credit đó khi tải tăng.

![Đi từ workload tới dòng VM. Chữ **s** trong tên size (Dsv5, Esv5) là hỗ trợ Premium SSD.](diagrams/vm-series.svg)

Bảng tóm tắt, kèm câu trong đề dùng đúng dòng đó:

| Dòng | Đặc điểm | Dùng cho AVD khi | Ví dụ trong đề |
|---|---|---|---|
| **D** (Dsv4, Dsv5, Dasv5) | Cân bằng CPU/RAM | Văn phòng, Office, Teams | Q5 Pool2 (Office + Teams) → Dsv4 |
| **E** (Esv5) | Nhiều RAM trên mỗi vCPU | Ứng dụng ngốn RAM | Q23 "memory optimized" → E |
| **F** (Fsv2) | Nhiều CPU trên mỗi RAM | Tính toán, build | Q23 "high CPU-to-memory" → F |
| **NV**, NVadsA10 v5 | GPU cho đồ họa/VDI | CAD, render, video | Q5 Pool1 → NVv3 |
| **NC / ND** | GPU cho tính toán/AI | Không phải lựa chọn VDI thông thường | |
| **B** (Bs, Bsv2) | Burstable, tích CPU credit | Dev/test, tải thất thường | Q43 "accumulate credits" → B |
| **A** | Cấp thấp, không có credit | Lab, không dùng cho người dùng thật | |
| **H** | HPC | Không dùng cho VDI | |

<!-- quiz -->
? Pool cho nhân viên thiết kế CAD cần tăng tốc đồ họa. Chọn dòng nào?
- NC-series
+ NV-series
- F-series
= NV (Visualization) dành cho VDI và đồ họa. NC/ND là GPU cho tính toán và AI, F là nhiều CPU.
? Đề nhắc "accumulate CPU credits when idle". Đó là dòng nào?
+ B-series
- D-series
- E-series
= B-series là burstable: tích credit khi rảnh, dùng credit khi tải cao (Q43).
<!-- /quiz -->

## 3. Tính số vCPU và số máy cho pool multi-session

Chọn xong dòng máy, câu hỏi tiếp theo là **mỗi máy bao nhiêu vCPU** và **cần bao nhiêu máy**. Microsoft đưa ra mật độ tham khảo: mỗi vCPU phục vụ được bao nhiêu người, tùy độ nặng của công việc (trang *Session host virtual machine sizing guidelines*):

| Workload | Người dùng / vCPU | VM ví dụ | Đĩa OS tối thiểu |
|---|---|---|---|
| Light | 6 | D2s_v5, D4s_v5 | 32 GB |
| Medium | 4 | D4s_v5, D8s_v5 | 32 GB |
| Heavy | 2 | D8s_v5, D16s_v5 | 32 GB |
| Power | 1 | D16s_v5 (+ GPU) | 64 GB |

Từ bảng này có hai công thức:

1. **Số người mỗi máy** = số vCPU của máy × số người/vCPU.
2. **Số máy cần** = số người dùng **đồng thời** ÷ số người mỗi máy, làm tròn lên.

Chữ "đồng thời" rất quan trọng. Nếu công ty chia ca, người ca sáng và ca chiều không dùng cùng lúc, nên chỉ tính số người của một ca.

**Ví dụ (Q55):** mỗi ca có 400 người, mỗi máy chứa 16 người, workload Medium. Số máy = 400 ÷ 16 = **25 máy**. Mỗi máy cần 16 ÷ 4 = **4 vCPU**.

**Ví dụ chịu lỗi (Q221):** cần phục vụ 60 phiên trên 4 máy, và khi 1 máy hỏng vẫn đủ chỗ. Lúc hỏng chỉ còn 3 máy, nên mỗi máy phải nhận 60 ÷ 3 = **20 phiên**. Đó là max session limit cần đặt.

Vài quy tắc đi kèm:
- Máy multi-session nên có **từ 4 vCPU trở lên**. Máy 2 vCPU không hợp cho môi trường thật.
- Từ khoảng 16 vCPU trở lên lợi ích giảm dần. Thường nên dùng nhiều máy 8–16 vCPU hơn là ít máy rất lớn, vì một máy hỏng sẽ ảnh hưởng ít người hơn.
- RAM tham khảo khoảng 2–4 GB mỗi người với Light/Medium, nhiều hơn với Heavy.

**Thử tính:** đổi số người dùng, workload và cỡ VM để xem số máy, max session limit, tổng vCPU cần quota và chi phí khi chạy 24/7 so với chỉ chạy giờ làm việc.

<!-- widget: vmcalc -->

<!-- quiz -->
? 300 người dùng đồng thời, workload Heavy (2 người/vCPU), host 8 vCPU. Cần bao nhiêu host?
- 10
+ 19
- 38
= Mỗi host chứa 8 × 2 = 16 người. ⌈300 ÷ 16⌉ = 19 host.
? Cần 80 phiên trên 5 host và vẫn đủ chỗ khi 1 host hỏng. Max session limit tối thiểu là bao nhiêu?
- 16
+ 20
- 80
= Khi hỏng 1 host thì còn 4 host, nên mỗi host phải nhận 80 ÷ 4 = 20 phiên.
<!-- /quiz -->

## 4. Chọn đĩa và các tùy chọn khi tạo VM

Mỗi session host có một **đĩa OS**. Với pool thật, nên dùng **Premium SSD** cho đĩa OS (nhớ là size phải có chữ s). **Standard SSD/HDD** rẻ hơn, hợp cho lab và thử nghiệm.

Có một lựa chọn đặc biệt hay ra đề là **Ephemeral OS disk**. Đĩa OS kiểu này không phải đĩa managed riêng mà nằm luôn trên cache hoặc đĩa tạm của máy chủ vật lý. Nhờ vậy nó **miễn phí, khởi động nhanh, reimage nhanh**, nhưng **mất hết dữ liệu khi reimage hoặc deallocate**. Điều này hợp với pool **Pooled** dùng FSLogix, vì dữ liệu người dùng đã nằm ngoài máy. Nó không hợp với pool **Personal**, nơi người dùng giữ dữ liệu trên máy.

Các điểm khác cần nhớ:

| Tùy chọn | Ghi chú cho đề thi |
|---|---|
| **Đĩa tạm (D:)** | Chứa pagefile. Muốn lấy chữ D cho đĩa dữ liệu: chuyển pagefile sang C, đổi chữ ổ đĩa tạm, gắn đĩa mới làm D, rồi chuyển pagefile về lại (Q30). |
| **Gen1 / Gen2** | **Trusted launch** (Secure Boot, vTPM) chỉ có trên **Gen2**. Windows 11 cần vTPM nên dùng Gen2. |
| **Băng thông mạng** | Bị giới hạn **theo size VM**. Thêm NIC không làm tăng băng thông, muốn nhiều hơn thì tăng size (Q133, Q238). |

<!-- quiz -->
? Pool pooled dùng FSLogix, muốn đĩa OS miễn phí và reimage nhanh. Chọn gì?
+ Ephemeral OS disk
- Premium SSD
- Standard HDD
= Ephemeral OS disk nằm trên cache/đĩa tạm của host, không tính phí đĩa OS, mất dữ liệu khi reimage. Hợp với pooled vì profile đã nằm trên FSLogix.
? VM thiếu băng thông mạng. Cách nào giải quyết được?
- Thêm NIC thứ hai
+ Đổi sang size VM lớn hơn
- Gắn thêm public IP
= Băng thông bị giới hạn theo size VM. Thêm NIC không tăng băng thông (Q133, Q238).
<!-- /quiz -->

## 5. Giảm chi phí

Tiền VM gồm tiền compute (tính khi máy chạy) và tiền license Windows (có thể miễn). Mỗi cách tiết kiệm dưới đây đánh vào một phần trong đó:

- **Dùng chung máy**: pool Pooled với Windows multi-session cho nhiều người dùng một máy. Đây là cách tiết kiệm cơ bản nhất.
- **Chỉ chạy khi cần**: máy ở trạng thái deallocated thì không tính tiền compute. **Scaling plan** và **Start VM on Connect** (bài Scaling) tự bật và tắt máy theo nhu cầu.
- **Cam kết dài hạn**: với máy chạy cả ngày, ổn định trong nhiều năm, **Reserved Instances** 1 hoặc 3 năm giảm tới khoảng 70%. **Azure Savings Plan for compute** cam kết số tiền mỗi giờ, linh hoạt hơn khi đổi dòng máy hoặc region.
- **Không trả tiền license Windows trong giá VM**: đặt `LicenseType = Windows_Client` (xem bài License).
- **Không trả tiền đĩa OS**: dùng Ephemeral OS disk cho pool Pooled.
- **Máy rẻ cho tải nhẹ**: B-series cho pool nhỏ hoặc dev/test.

Một lựa chọn rẻ nhưng **không dùng cho người dùng thật** là **Spot VM**: Azure có thể thu hồi máy bất cứ lúc nào, nên chỉ hợp với dev/test.

<!-- quiz -->
? Số host chạy cả ngày, ổn định trong 3 năm. Cách giảm chi phí compute nhiều nhất?
+ Reserved Instances 3 năm
- Spot VM
- Đổi sang Standard HDD
= Reserved Instances giảm tới khoảng 70% cho tải ổn định. Spot VM có thể bị thu hồi nên không dùng cho người dùng thật.
<!-- /quiz -->

## 6. Quota vCPU

Mỗi subscription có **giới hạn số vCPU (quota) theo từng region và từng family**. Khi tạo thêm máy mà vượt quota thì việc triển khai bị từ chối. Ví dụ đang dùng 40/50 vCPU của family Dsv3, cần thêm 10 máy D8s_v3 (80 vCPU) thì phải **gửi yêu cầu tăng quota** trong *Service and subscription limits* (Q16). Tắt bớt máy hay đổi size chỉ là chữa cháy.

<!-- quiz -->
? Triển khai thêm 10 VM D8s_v3 thì báo vượt quota vCPU. Cách xử lý đúng?
- Tắt bớt VM đang chạy
+ Gửi yêu cầu tăng quota vCPU cho family đó ở region đó
- Đổi sang size có chữ s
= Quota tính theo region và theo family. Tắt VM hay đổi size chỉ là chữa cháy (Q16).
<!-- /quiz -->

## Tóm tắt theo dạng câu hỏi

- **"Minimize costs" + Office/Teams** → D-series có chữ s, pool Pooled multi-session.
- **"Graphics/CAD/video" + pooled** → NV-series.
- **"Credits"/"burst"** → B-series.
- **"Vẫn đủ chỗ khi một máy hỏng"** → chia tổng số phiên cho (số máy − 1).
- **Băng thông VM không đủ** → tăng size VM.
- **Không triển khai được vì vượt vCPU** → tăng quota.

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Pool1 render đồ họa nặng cho 10 người (pooled), cần premium storage, "must minimize costs". Chọn size nào?
@ 5
- NCv3
+ NVv3
- Dv4
- Ev4
= NV là dòng GPU dành cho đồ họa/VDI và có premium storage. NC là GPU tính toán thuần, đắt hơn; Dv4 không có GPU và không có chữ **s**.
? Pool2 chỉ chạy Office 365 và Teams, cần premium storage, chi phí thấp. Chọn size nào?
@ 5
- NVv3
+ Dsv4
- Dv4
- Fsv2
= Office/Teams là workload đa dụng → D-series. Chữ **s** trong `Dsv4` nghĩa là hỗ trợ Premium SSD; `Dv4` thì không.
? HostPool1 cần tỉ lệ CPU/RAM cao, HostPool2 cần RAM/CPU cao. Ghép dòng VM nào?
@ 23
+ HostPool1: F-series, HostPool2: E-series
- HostPool1: E-series, HostPool2: F-series
- HostPool1: D-series, HostPool2: N-series
= **F** = compute optimized (nhiều CPU), **E** = memory optimized (nhiều RAM). D cân bằng, N có GPU.
? Subscription đã dùng 40/50 vCPU ở West US, host pool mới cần thêm nhiều VM D8s_v3. Làm gì để triển khai được?
@ 16
- Thêm resource lock cho subscription
- Stop một VM đang chạy
+ Gửi support request tăng quota vCPU
- Đổi region của host pool hiện có
= Thiếu vCPU là giới hạn **quota**; chỉ tăng quota (Service and subscription limits) mới giải quyết bền vững.
? Cần thêm data disk mới cho session host Host1 trong Pool1. Sửa đối tượng nào?
@ 41
+ Máy ảo Host1
- Host pool Pool1
- Workspace1
- Application group Default Desktop
= Đĩa gắn vào **VM**. Host pool, workspace, app group chỉ là đối tượng logic của AVD.
? 400 người mỗi ca (3 ca không chồng nhau), mỗi host tối đa 16 người, workload Medium. Cần bao nhiêu host?
@ 55
- 75
+ 25
- 16
- 100
= Tính theo **một ca**: 400 / 16 = 25 host. Medium ≈ 4 người/vCPU nên mỗi host 16/4 = 4 vCPU.
? Session host đang dùng 95% băng thông mạng giờ cao điểm. Muốn tăng throughput thì làm gì?
@ 133
- Thêm NIC thứ hai
- Bật Write Accelerator
+ Tăng kích thước VM
- Bật RDP Shortpath
= Băng thông mạng tối đa của Azure VM do **size VM** quyết định. Thêm NIC không tăng tổng băng thông.
? App phải cài ở ổ D (500 GB), nhưng D: đang là Temporary Storage chứa pagefile. Bước đầu tiên là gì?
@ 30
+ Chuyển page file sang ổ C
- Gắn đĩa mới và gán chữ D
- Đổi chữ ổ Temporary Storage
- Mark Temporary Storage là Active
= Thứ tự: pagefile → C, đổi chữ ổ tạm, thêm đĩa mới làm D, rồi trả pagefile về ổ tạm để giữ hiệu năng.
<!-- /quiz -->
