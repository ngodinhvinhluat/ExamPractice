# Scaling plan, Start VM on Connect, tiết kiệm compute
<!-- refs: scaling startvm automation autoscaletrouble -->

Máy ảo Azure chỉ tính tiền compute khi đang chạy. Máy đã tắt hẳn (deallocated) thì không tính. Vì vậy cách tiết kiệm lớn nhất cho AVD là **chỉ bật số máy vừa đủ cho số người đang dùng**. AVD có hai tính năng làm việc này, và hai tính năng bổ sung cho nhau:

- **Scaling plan (autoscale)** bật và tắt máy **theo lịch và theo tải**: sáng bật dần, trưa giữ đủ, chiều tắt dần, đêm tắt gần hết.
- **Start VM on Connect** bật một máy **khi có người kết nối** mà không còn máy nào đang chạy có chỗ trống.

Bài này giải thích từng tính năng, rồi nói qua cách làm cũ bằng Azure Automation vì đề vẫn còn hỏi.

## 1. Scaling plan (autoscale)

Một scaling plan chứa một hoặc nhiều **lịch (schedule)**, ví dụ một lịch cho ngày thường và một lịch cho cuối tuần. Mỗi lịch chia một ngày thành **4 giai đoạn**, giống nhịp làm việc của một văn phòng:

1. **Ramp-up** (đầu giờ sáng): người dùng bắt đầu vào. Autoscale bật sẵn một số máy tối thiểu để người đến sớm không phải chờ, rồi bật thêm khi tải tăng. Giai đoạn này **không tắt máy**.
2. **Peak** (giờ cao điểm): giữ đủ máy cho số người đông nhất.
3. **Ramp-down** (cuối giờ chiều): người dùng về dần. Autoscale dồn phiên vào ít máy hơn và tắt các máy đã trống.
4. **Off-peak** (ngoài giờ): chỉ giữ số máy tối thiểu.

![Pool 20 host trong một ngày. Số host chạy bám theo số phiên, nên ngoài giờ gần như không tốn tiền compute.](diagrams/scaling-day.svg)

Trong mỗi giai đoạn, autoscale quyết định số máy dựa trên hai thiết lập:

- **Minimum percentage of hosts**: số máy luôn bật, tính theo phần trăm tổng số máy. Ví dụ ramp-up đặt 20% cho pool 20 máy thì đầu giờ có sẵn **4 máy** (Q54).
- **Capacity threshold**: ngưỡng tỉ lệ sử dụng, tính bằng số phiên ÷ sức chứa của các máy đang chạy. Vượt ngưỡng thì bật thêm máy. Số máy cần = số phiên ÷ (max session limit × capacity threshold).

Ngoài ra mỗi giai đoạn có thể đặt **load balancing** riêng: thường là breadth-first lúc ramp-up và peak để người dùng có nhiều tài nguyên, depth-first lúc ramp-down để dồn phiên và tắt được máy. Riêng ramp-down còn có các thiết lập để xử lý người chưa đăng xuất: **force logoff** (buộc đăng xuất), **wait time** (thời gian chờ) và **notification** (tin nhắn báo trước). Nếu không bật force logoff thì máy còn người dùng sẽ chưa tắt được.

Để scaling plan chạy được, cần thêm hai điều kiện:

- **Gán đúng host pool:** scaling plan phải **cùng region** và **cùng loại pool** (Pooled hoặc Personal) với host pool (Q237).
- **Cấp quyền:** service principal **"Azure Virtual Desktop"** phải có role **Desktop Virtualization Power On Off Contributor** ở subscription hoặc resource group chứa máy, vì nó vừa bật vừa tắt máy. Người gán scaling plan cho host pool cần quyền ghi trên cả host pool và scaling plan, ví dụ Owner hoặc Desktop Virtualization Contributor (Q293–Q297).

**Thử tay:** đổi giờ bắt đầu, % tối thiểu và capacity threshold để xem số host chạy theo từng giờ. Bấm vào một cột để xem cách tính.

<!-- widget: scaleplan -->

<!-- quiz -->
? Pool 30 host, ramp-up minimum percentage of hosts 20%. Đầu giai đoạn ramp-up có bao nhiêu host chạy sẵn?
- 2
+ 6
- 20
= 20% × 30 = 6 host.
? Max session limit 10, capacity threshold 50%, đang có 120 phiên. Theo công thức autoscale cần bao nhiêu host?
- 12
+ 24
- 60
= Host cần = phiên ÷ (max × threshold) = 120 ÷ (10 × 50%) = 24.
? Không gán được scaling plan cho host pool. Nguyên nhân có thể là gì?
+ Scaling plan ở region khác host pool
- Host pool dùng depth-first
- Scaling plan có hai schedule
= Scaling plan phải cùng region và cùng loại pool với host pool (Q237).
? Service principal Azure Virtual Desktop cần role nào để scaling plan chạy?
- Desktop Virtualization Power On Contributor
+ Desktop Virtualization Power On Off Contributor
- Virtual Machine Contributor
= Scaling plan vừa bật vừa tắt VM, nên cần Power On Off Contributor.
<!-- /quiz -->

## 2. Start VM on Connect

Scaling plan làm việc theo lịch, nhưng có lúc người dùng kết nối vào giờ mà mọi máy đều đã tắt, hoặc các máy đang chạy đã đầy. **Start VM on Connect** xử lý đúng tình huống này: khi người dùng kết nối mà **không còn máy đang chạy nào có chỗ trống**, AVD tự bật một máy đang deallocated cho họ.

- Bật trong **Properties của host pool** (Q57, Q299).
- Cần cấp role **Desktop Virtualization Power On Contributor** cho service principal **Azure Virtual Desktop** (Q79, Q231). Role này chỉ cần quyền bật, không cần quyền tắt. Managed identity của VM không dùng được, vì lúc đó VM đang tắt.

![Start VM on Connect chỉ bật VM đang tắt khi mọi host đang chạy đã hết chỗ.](diagrams/startvm.svg)

**Tính nhanh (Q279):** max session limit 5, Host1 có 3 phiên, Host2 có 2 phiên, Host3 đang tắt. Còn trống 2 + 3 = 5 chỗ trên các máy đang chạy, nên 5 người tiếp theo vẫn vào Host1 và Host2. Người thứ **6** mới làm Host3 khởi động.

<!-- quiz -->
? Max 4 phiên. Host1 có 4 phiên, Host2 có 2, Host3 đang tắt. Người thứ mấy kế tiếp làm Host3 bật?
- Người thứ 7
- Người thứ 8
+ Người thứ 9
= Đang có 6 phiên. Host2 còn 2 chỗ cho người thứ 7 và 8. Người thứ 9 không còn chỗ, nên Start VM on Connect bật Host3.
? Start VM on Connect bật ở đâu?
+ Properties của host pool
- Trong scaling plan
- Trên từng session host
= Start VM on Connect là thuộc tính của host pool (Q57, Q299).
<!-- /quiz -->

## 3. Cách cũ: Azure Automation

Trước khi có scaling plan, người ta tự viết công cụ bật tắt máy bằng Azure Automation. Đề cũ vẫn còn những câu này, nên cần nhận ra chúng:

| Công cụ | Ghi chú |
|---|---|
| Scaling tool (Automation runbook + Logic App) | Có trong đề cũ (Q190). Hiện nay đã thay bằng scaling plan. |
| Xác thực cho runbook | Dùng **managed identity** của Automation account. Run As account đã bị ngừng (Q192). |
| Start/Stop VMs during off-hours (v1) | Biến `External_ExcludeVMNames` để loại trừ máy không được tắt (Q197). |
| "VM chỉ chạy trong giờ làm việc" (case Contoso) | Đáp án theo đề: Azure Automation. Thực tế hiện nay: scaling plan (Q226, Q342). |

<!-- quiz -->
? Runbook Azure Automation cần xác thực để tắt VM. Dùng gì?
- Run As account
+ Managed identity của Automation account
- Tài khoản admin lưu trong biến
= Run As account đã bị ngừng (Q192).
<!-- /quiz -->

## 4. Mẹo đọc đề

- "Bật thêm máy khi nhu cầu tăng", "tắt máy ngoài giờ" → **scaling plan**.
- "Người dùng kết nối vào lúc máy đang tắt" → **Start VM on Connect**.
- "Phân bổ tài nguyên theo số phiên" → **scaling plan**, không phải VMSS hay load balancer (Q223).
- Scaling plan ở region khác hoặc khác loại pool → không gán được.

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? HostPool1 có 20 host. Scaling plan ramp-up lúc 08:00: Minimum percentage of hosts 20%, load balancing Breadth-first. Lúc 08:00 bật bao nhiêu host?
@ 54
- 2
+ 4
- 12
- 20
= 20% × 20 = 4 host. Breadth-first chia phiên đều trên các host đang chạy; capacity threshold chỉ quyết định khi nào bật thêm.
? Cần đặt scale factor 125% cho phiên remote. Sửa ở mục nào của host pool?
@ 57
+ RDP Properties
- Properties
- Overview (Registration key)
- Scaling plan
= `desktopscalefactor:i:125` nằm trong **RDP Properties**. Start VM on connect ở **Properties**; registration key ở **Overview**.
? Bật Start VM on connect cho Pool1, đã tạo Role1 có quyền start VM. Gán Role1 cho service principal nào?
@ 79
- Managed identity của Host1
+ Azure Virtual Desktop (trước đây Windows Virtual Desktop)
- Microsoft Graph
- Azure Automation
= Dịch vụ AVD mới là bên bật VM. VM đang tắt không thể tự bật bằng identity của nó.
? Runbook Azure Automation cần quyền để scale Pool1, ít công quản trị nhất. Cấu hình gì?
@ 192
+ Managed identity của Automation account
- Run As account
- gMSA trong Azure AD DS
- Connection asset với secret
= Managed identity không phải quản lý secret. Run As account đã bị ngừng.
? Start/Stop VMs during off-hours: cấu hình VM nào không bao giờ bị tắt ở đâu?
@ 197
- Diagnostic settings
- Action group
+ Automation variable (External_ExcludeVMNames)
- Scheduled task trên VM
= Bản v1 dùng các **Automation variable**; `External_ExcludeVMNames` liệt kê VM loại trừ.
? Pooled HostPool1 cần cấp phát tài nguyên động theo số phiên mỗi host. Tạo gì?
@ 223
- Azure Load Balancer
- Virtual machine scale set
+ Scaling plan
- Availability set
= Scaling plan (autoscale) bật/tắt host theo lịch và theo capacity threshold. Các lựa chọn khác không tích hợp broker AVD.
? Yêu cầu: chia phiên mới trên mọi host đang chạy; bật thêm host khi vượt 30 phiên/host. Thuật toán nào?
@ 190
+ Breadth-first
- Depth-first
- Azure Load Balancer
= "Distribute across all running hosts" = **breadth-first**. Broker tự cân bằng, không dùng Azure Load Balancer.
? Update Management (bản cũ) cho session host. Cần hai điều kiện tiên quyết nào?
@ 216
+ Log Analytics workspace và Azure Automation account
- Application Insights và Network Watcher
- Service Health và Recovery Services vault
= Update Management cũ lưu dữ liệu ở Log Analytics và chạy deployment qua Automation. Nay thay bằng Azure Update Manager.
<!-- /quiz -->
