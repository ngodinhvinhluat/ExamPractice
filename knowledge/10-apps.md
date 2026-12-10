# Ứng dụng: app attach, Teams, OneDrive, App Masking
<!-- refs: msix msixappattach teams multimedia fsapprule remoteapptrouble clients webclient email -->

Có hai cách đưa ứng dụng tới người dùng AVD: **cài thẳng vào image** của session host (bài Image), hoặc **gắn vào phiên khi cần** bằng app attach. Ngoài chuyện cài đặt, một số ứng dụng cần cấu hình riêng để chạy tốt trên AVD, nổi bật là Teams và OneDrive. Bài này đi qua app attach, Teams, OneDrive, cách ẩn ứng dụng theo nhóm bằng App Masking, và cuối cùng là các client mà người dùng dùng để kết nối.

## 1. App attach: gắn ứng dụng vào phiên thay vì cài vào image

Cài mọi ứng dụng vào image thì mỗi lần cập nhật một ứng dụng lại phải làm image mới. **App attach** tách ứng dụng ra khỏi image: ứng dụng được **đóng gói** thành một file ảnh đĩa đặt trên file share, và khi người dùng đăng nhập thì AVD **gắn (mount)** file đó vào phiên. Ứng dụng không cài vào Windows và chỉ có mặt trong phiên của người được gán (Q132, Q167).

![App attach: ứng dụng nằm trong file ảnh đĩa trên share và chỉ được mount vào phiên.](diagrams/app-attach.svg)

**Quy trình đóng gói và triển khai (Q136, Q175):**
1. Tạo **chứng chỉ ký** (signing certificate). Session host phải tin chứng chỉ này.
2. Dùng **MSIX Packaging Tool** chuyển bộ cài MSI/EXE thành **gói MSIX**, rồi ký bằng chứng chỉ.
3. Dùng **msixmgr.exe** giải nén gói MSIX vào một **image VHDX, VHD hoặc CIM**.
4. Upload image lên **SMB share** (Azure Files, Azure NetApp Files, file server). **Không dùng Blob** (Q179).
5. Thêm package vào host pool và gán cho người dùng hoặc app group.

**Điều kiện hỗ trợ:**
- OS: Windows 10/11 **Enterprise** và **multi-session**. Windows Pro không được hỗ trợ (Q172).
- Danh tính: bản cũ (MSIX app attach) hỗ trợ host join AD DS và Entra DS. Bản mới (*App attach*) hỗ trợ thêm host Entra-joined (Q269).
- Người dùng phải **vừa được gán desktop/app group, vừa được gán package** mới dùng được ứng dụng (Q107).

<!-- quiz -->
? Image app attach (VHDX/CIM) lưu ở đâu?
+ SMB share (Azure Files, ANF, file server)
- Blob container
- Trong image của session host
= Không dùng Blob (Q179).
? Công cụ nào giải nén gói MSIX vào image VHDX/CIM?
+ `msixmgr.exe`
- MSIX Packaging Tool
- Sysprep
= MSIX Packaging Tool tạo gói, msixmgr giải nén gói vào image (Q136, Q175).
? Người dùng được gán package app attach nhưng không thấy app. Thiếu gì?
+ Gán người dùng vào desktop/app group của host pool
- Cài app lên session host
- Bật drain mode
= Phải được gán cả app group lẫn package (Q107).
<!-- /quiz -->

## 2. Microsoft Teams trên AVD

Nếu chạy Teams trên session host như bình thường, mọi hình ảnh và âm thanh cuộc gọi phải xử lý trên máy ảo rồi gửi về client, nên giật và tốn tài nguyên. Giải pháp là **media offload**: phần âm thanh/video được chuyển về **xử lý ngay trên máy người dùng**, còn session host chỉ lo phần giao diện.

![WebRTC Redirector chuyển audio/video từ session host về client.](diagrams/teams-offload.svg)

Để media offload hoạt động, **trên session host** cần:

| Thành phần | Ghi chú |
|---|---|
| Registry `HKLM\SOFTWARE\Microsoft\Teams\IsWVDEnvironment = 1` | Cho Teams biết nó đang chạy trong AVD |
| **Remote Desktop WebRTC Redirector Service** | Dịch vụ chuyển media về client. Thiếu thì chỉ chat được, gọi không tối ưu (Q124, Q143) |
| **Microsoft Visual C++ Redistributable** | Điều kiện tiên quyết cho **Teams mới** (Q180) |
| Teams bản cho VDI (per-machine hoặc MSIX) | |

**Trên client** chỉ cần Windows App hoặc Remote Desktop client bản mới. Bật mã hóa video bằng phần cứng trên client: `HKCU\SOFTWARE\Microsoft\Terminal Server Client\Default\AddIns\WebRTC Redirector\UseHardwareEncoding = 1` (Q183).

<!-- quiz -->
? Teams trên AVD chỉ chat được, gọi video không tối ưu. Thiếu gì trên session host?
+ Remote Desktop WebRTC Redirector Service
- RDP Shortpath trên client
- FSLogix Office Container
= Thiếu WebRTC Redirector thì không có media offload (Q124, Q143).
<!-- /quiz -->

## 3. OneDrive

- Cài **per-machine** (`OneDriveSetup.exe /allusers`) trong image, kết hợp FSLogix để giữ cache OneDrive trong profile (Q154).
- Muốn OneDrive **tự chạy khi người dùng mở RemoteApp**: RemoteApp chạy trên session host, nên cấu hình cũng nằm **trên session host**. Đặt khóa Run `HKLM\Software\Microsoft\Windows\CurrentVersion\Run\OneDrive = "...\OneDrive.exe" /background`. Client không cần làm gì (Q184, Q186, Q292).

<!-- quiz -->
? OneDrive cần tự chạy cùng RemoteApp. Cấu hình ở đâu?
+ Registry Run key trên session host
- Client Remote Desktop của người dùng
- RDP Properties
= RemoteApp chạy trên session host, nên lệnh tự khởi động OneDrive đặt trong khóa Run của HKLM trên host. Client không cần cấu hình gì (Q184, Q186, Q292).
<!-- /quiz -->

## 4. FSLogix App Masking: ẩn ứng dụng theo nhóm

Với RemoteApp, mỗi nhóm được publish ứng dụng riêng. Nhưng khi người dùng mở **cả desktop**, họ thấy mọi ứng dụng cài trên máy. **App Masking** giải quyết việc này: nó **ẩn** ứng dụng, thư mục, registry, font, máy in theo user hoặc group **ngay trong phiên desktop** (Q254).

- **Soạn rule** bằng **Rule Editor** trên máy quản trị (cài `FSLogixAppsSetup.exe`, `FSLogixAppsRuleEditorSetup.exe`, `FSLogixAppsJavaRuleEditorSetup.exe`). Session host chỉ cần `FSLogixAppsSetup.exe` (Q165).
- **Triển khai**: copy file `.fxr` (rule) và `.fxa` (assignment, ai bị áp rule) vào **`C:\Program Files\FSLogix\Apps\Rules`** trên **mọi session host** (Q125, Q134).
- **Thứ tự ưu tiên** khi nhiều assignment cùng áp: **user ưu tiên hơn group**. Group có *Applies = Yes* thắng *Everyone* (Q146).
- Assignment dựa trên **SID của AD**, nên trên host Entra-joined chỉ người dùng hybrid dùng được (Q174).

<!-- quiz -->
? File rule App Masking (.fxr, .fxa) đặt ở đâu?
+ `C:\Program Files\FSLogix\Apps\Rules` trên mọi session host
- Share FSLogix profile
- Chỉ trên máy quản trị
= App Masking được thực thi trên từng session host, nên file rule phải có mặt trên mọi host (Q125, Q134).
<!-- /quiz -->

## 5. Client để kết nối AVD

Người dùng cần một client để kết nối. Mỗi loại client có giới hạn riêng mà đề hay hỏi:

| Client | Ghi chú |
|---|---|
| **Windows App / Remote Desktop client (MSRDC)** | Đầy đủ tính năng: nhiều màn hình, camera, Teams, Shortpath. Cài cho mọi người dùng trên máy: `msiexec /i ... ALLUSERS=1` (Q149). Reset client: `msrdcw.exe /reset` (Q126). |
| **Web client** (HTML5) | Chạy trên Edge, Chrome, Firefox, Safari trên Windows/macOS/Linux/ChromeOS. **Không có trên IE và không có trên điện thoại** (Q4, Q148). Dùng khi người dùng **không được cài ứng dụng** (Q128). |
| iOS/iPadOS, Android, macOS | Ứng dụng trên store. Tìm feed bằng email (email discovery) dựa vào bản ghi DNS **TXT `_msradc`** (Q1). |
| **Remote Desktop Connection (mstsc)**, RADC | **Không** kết nối được AVD qua broker. Không hỗ trợ watermark (Q112). |
| Windows 8.1 | Không còn được hỗ trợ (Q3). |

<!-- quiz -->
? Người dùng Windows không được phép cài app. Dùng client nào?
+ Web client trên Edge hoặc Chrome
- Remote Desktop Connection (mstsc)
- Windows App
= Web client chạy trong trình duyệt nên không phải cài gì. mstsc không kết nối được AVD qua broker (Q128).
? Email discovery dùng bản ghi DNS nào?
+ TXT `_msradc`
- CNAME `_msradc`
- SRV `_rdp`
= Bản ghi TXT chứa URL feed discovery (Q1).
<!-- /quiz -->
