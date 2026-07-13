---
name: security-monitoring
description: 監控專案使用的第三方套件、Linux 系統、Apache/Nginx 等基礎架構是否有公開漏洞（CVE）需要升級修補。在引入任何新套件前、部署前、以及定期排程時使用。當使用者提到漏洞、CVE、資安、套件安全、伺服器安全時使用此技能。
---

# 資訊安全模組（Security Monitoring）

## 目的
兩件事：**(1) 新套件引入前的安全審查**、**(2) 既有依賴與系統的持續漏洞監控**。

## 一、新套件引入前檢查清單
- GitHub repo 健康度：star 數、最近 commit 日期（一年沒更新警戒）、issue 回應狀況、維護者是否為官方組織
- 是否有 typosquatting 嫌疑（套件名跟知名套件差一個字母 = 高危）
- 查漏洞資料庫：[OSV.dev](https://osv.dev)（Google 維護，免費 API）
- License 可否商用（交叉 data-verification 模組）

## 二、持續漏洞監控

### 建議工具（皆為大廠/官方開源，安全可靠）
- [OSV-Scanner](https://github.com/google/osv-scanner)（Google 官方）：掃描專案依賴（requirements.txt、package.json 等）比對已知漏洞
- [Trivy](https://github.com/aquasecurity/trivy)（Aqua Security）：掃描容器映像、檔案系統、Linux 套件、設定檔錯誤，一套搞定
- [Dependabot](https://docs.github.com/en/code-security/dependabot)（GitHub 內建，免費）：自動偵測依賴漏洞並發 PR 升級
- 官方漏洞公告訂閱：Ubuntu Security Notices（USN）、Apache 官方 announce 郵件列表、[NVD](https://nvd.nist.gov)

### 自動化排程（範例）
```yaml
# .github/workflows/security-scan.yml — 每週一自動掃描
on:
  schedule: [{cron: "0 1 * * 1"}]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: google/osv-scanner-action/osv-scanner-action@v2
```

## 三、伺服器基本盤（若專案有 Linux/Apache）
- `unattended-upgrades` 開啟安全性自動更新（Ubuntu 內建）
- Apache/Nginx 追蹤官方版本公告，重大 CVE 48 小時內修補
- 最小化原則：不需要的服務關掉、不需要的 port 不開、fail2ban 防暴力破解

## 分級反應
- Critical/High CVE：立即通知使用者並提供升級指令
- Medium：列入本週修補清單
- Low：月報彙整

## 產出
`security_report.md`：日期 / 掃描範圍 / 發現漏洞（CVE 編號、等級、影響套件、修補指令）
