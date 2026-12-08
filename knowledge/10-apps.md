# Ứng dụng: app attach, Teams, OneDrive, App Masking
<!-- refs: msix msixappattach teams multimedia fsapprule remoteapptrouble clients webclient email -->

## 1. App attach (MSIX app attach)

Ứng dụng được **đóng gói container hóa** và **mount động** vào session host khi người dùng đăng nhập. Ứng dụng không cài vào OS và chỉ có mặt trong phiên (Q132, Q167).

![App attach: ứng dụng nằm trong file ảnh đĩa trên share và chỉ được mount vào phiên.](diagrams/app-attach.svg)

**Quy trình (Q136, Q175):**
1. Tạo **chứng chỉ ký** (signing certificate). Session host phải tin chứng chỉ này.
2. Dùng **MSIX Packaging Tool** chuyển MSI/EXE thành **gói MSIX** và ký.
3. Dùng **msixmgr.exe** giải nén gói vào **image VHDX/VHD/CIM**.
4. Upload image lên **SMB share** (Azure Files, ANF, file server). **Không dùng Blob** (Q179).
5. Thêm package vào host pool và gán cho người dùng/app group.

**Hỗ trợ:**
- OS: Windows 10/11 **Enterprise** và **multi-session**. Windows Pro không được hỗ trợ (Q172).
- Danh tính: MSIX app attach (bản cũ) hỗ trợ AD DS và Entra DS. *App attach* mới hỗ trợ thêm host Entra-joined (Q269).
- Người dùng phải **vừa được gán desktop/app group vừa được gán package** mới dùng được (Q107).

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

Muốn gọi/họp được tối ưu (media offload về client), **trên session host** cần:

![WebRTC Redirector chuyển audio/video từ session host về client.](diagrams/teams-offload.svg)

| Thành phần | Ghi chú |
|---|---|
| Registry `HKLM\SOFTWARE\Microsoft\Teams\IsWVDEnvironment = 1` | Cho Teams biết đang chạy trong AVD |
| **Remote Desktop WebRTC Redirector Service** | Thiếu thì chỉ có chat (Q124, Q143) |
| **Microsoft Visual C++ Redistributable** | Điều kiện tiên quyết cho **Teams mới** (Q180) |
| Teams bản VDI (per-machine / MSIX) | |

**Trên client:** chỉ cần Windows App/Remote Desktop client bản mới. Hardware encoding: `HKCU\SOFTWARE\Microsoft\Terminal Server Client\Default\AddIns\WebRTC Redirector\UseHardwareEncoding = 1` (Q183).

<!-- quiz -->
? Teams trên AVD chỉ chat được, gọi video không tối ưu. Thiếu gì trên session host?
+ Remote Desktop WebRTC Redirector Service
- RDP Shortpath trên client
- FSLogix Office Container
= Thiếu WebRTC Redirector thì không có media offload (Q124, Q143).
<!-- /quiz -->

## 3. OneDrive

- Cài **per-machine** (`OneDriveSetup.exe /allusers`) trong image, kết hợp FSLogix để giữ cache (Q154).
- Muốn OneDrive **tự chạy với RemoteApp**: trên **session host**, đặt `HKLM\Software\Microsoft\Windows\CurrentVersion\Run\OneDrive = "...\OneDrive.exe" /background`. Không cần làm gì trên client (Q184, Q186, Q292).

<!-- quiz -->
? OneDrive cần tự chạy cùng RemoteApp. Cấu hình ở đâu?
+ Registry Run key trên session host
- Client Remote Desktop của người dùng
- RDP Properties
= RemoteApp chạy trên session host, nên lệnh tự khởi động OneDrive đặt trong khóa Run của HKLM trên host. Client không cần cấu hình gì (Q184, Q186, Q292).
<!-- /quiz -->

## 4. FSLogix Application Masking

- **Ẩn** ứng dụng, thư mục, registry, font, máy in theo user/group **ngay trong phiên desktop** (Q254).
- Công cụ: **Rule Editor** trên máy quản trị (cài `FSLogixAppsSetup.exe`, `FSLogixAppsRuleEditorSetup.exe`, `FSLogixAppsJavaRuleEditorSetup.exe`). Session host chỉ cần `FSLogixAppsSetup.exe` (Q165).
- Triển khai: copy file `.fxr` (rule) và `.fxa` (assignment) vào **`C:\Program Files\FSLogix\Apps\Rules`** trên **mọi session host** (Q125, Q134).
- Thứ tự đánh giá assignment: **user ưu tiên hơn group**. Group có *Applies = Yes* thắng *Everyone* (Q146).
- Gán theo **SID AD**, nên trên host Entra-joined chỉ user hybrid dùng được (Q174).

<!-- quiz -->
? File rule App Masking (.fxr, .fxa) đặt ở đâu?
+ `C:\Program Files\FSLogix\Apps\Rules` trên mọi session host
- Share FSLogix profile
- Chỉ trên máy quản trị
= App Masking được thực thi trên từng session host, nên file rule phải có mặt trên mọi host (Q125, Q134).
<!-- /quiz -->

## 5. Client Remote Desktop

| Client | Ghi chú |
|---|---|
| **Windows App / Remote Desktop client (MSRDC)** | Đầy đủ tính năng: đa màn hình, camera, Teams, Shortpath. Cài cho mọi người dùng trên máy: `msiexec /i ... ALLUSERS=1` (Q149). Reset client: `msrdcw.exe /reset` (Q126). |
| **Web client** (HTML5) | Edge, Chrome, Firefox, Safari trên Windows/macOS/Linux/ChromeOS. **Không có IE, không có trên điện thoại** (Q4, Q148). Dùng khi người dùng **không được cài app** (Q128). |
| iOS/iPadOS, Android, macOS | App trên store. Email discovery dùng bản ghi DNS **TXT `_msradc`** (Q1). |
| **Remote Desktop Connection (mstsc)**, RADC | **Không** dùng để kết nối AVD (ARM) qua broker. Không hỗ trợ watermark (Q112). |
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
