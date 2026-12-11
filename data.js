/* ==========================================================================
   統計学アトラス (Statistics Atlas) — Educational Content & Structured Data
   ========================================================================== */

window.STATS_ATLAS_DATA = (function () {
  "use strict";

  const DISTRIBUTIONS = {
    normal: {
      name: "正規分布（ガウス分布）",
      en: "Normal Distribution",
      type: "連続型",
      formula: "f(x) = 1 / (σ√(2π)) · exp(-(x - μ)² / (2σ²))",
      summary:
        "平均 μ を中心に左右対称の釣り鐘型を描く、最も重要な確率分布。身長・テストの点数・測定誤差など、多数の小さな独立要因の和で表れる",
      useCases: ["身長や製品の寸法ばらつき", "偏差値や標準化（Zスコア）", "中心極限定理による標本平均の近似"],
      keyPoint: "平均 ±1σ に約68.3%、±2σ に約95.4%、±3σ に約99.7%のデータが収まる",
      params: [
        { key: "mu", label: "平均 μ", min: -3, max: 3, step: 0.2, default: 0 },
        { key: "sigma", label: "標準偏差 σ", min: 0.5, max: 2.5, step: 0.1, default: 1.0 }
      ]
    },
    binomial: {
      name: "二項分布",
      en: "Binomial Distribution",
      type: "離散型",
      formula: "P(X = k) = nCk · p^k · (1 - p)^(n - k)",
      summary:
        "「成功か失敗か」の2択の試行（ベルヌーイ試行）を独立に n 回繰り返したとき、成功回数 k の確率を表す分布",
      useCases: ["コインを20回投げたときの表の回数", "広告を100回表示したときのクリック数", "工場ラインでの不良品個数"],
      keyPoint: "期待値は np、分散は np(1-p)。n が大きいと正規分布に近づく",
      params: [
        { key: "n", label: "試行回数 n", min: 5, max: 40, step: 1, default: 16 },
        { key: "p", label: "成功確率 p", min: 0.05, max: 0.95, step: 0.05, default: 0.5 }
      ]
    },
    poisson: {
      name: "ポアソン分布",
      en: "Poisson Distribution",
      type: "離散型",
      formula: "P(X = k) = (λ^k · e^(-λ)) / k!",
      summary:
        "一定時間・一定面積の中でまれに起こる出来事の発生回数を表す分布。パラメータは平均発生回数 λ（ラムダ）のみ",
      useCases: ["コールセンターへの1時間あたり着信件数", "Webサーバーへの1秒あたりアクセス数", "1ページあたりの誤字脱字の数"],
      keyPoint: "期待値も分散も λ になる",
      params: [
        { key: "lambda", label: "平均発生回数 λ", min: 0.5, max: 16, step: 0.5, default: 4.0 }
      ]
    },
    t: {
      name: "t分布（スチューデントのt分布）",
      en: "Student's t-Distribution",
      type: "連続型",
      formula: "t = (x̄ - μ) / (s / √n)   [自由度 df = n - 1]",
      summary:
        "母分散 σ² が未知のとき、標本から計算した不偏標準偏差 s で母平均を推定・検定するための分布。正規分布より裾野が厚い（極端な値が出やすい）",
      useCases: ["少サンプルでの平均値の信頼区間", "2グループの平均の差を比べる t検定", "回帰係数の有意性検定"],
      keyPoint: "自由度 df が大きい（おおむね30以上）と、破線の標準正規分布にほぼ一致する",
      params: [
        { key: "df", label: "自由度 df", min: 1, max: 30, step: 1, default: 3 }
      ]
    },
    chisq: {
      name: "カイ二乗分布（χ²分布）",
      en: "Chi-Square Distribution",
      type: "連続型（0以上）",
      formula: "χ² = Z₁² + Z₂² + … + Z_k²   [自由度 df = k]",
      summary:
        "独立な標準正規分布に従う変数を2乗して k 個足し合わせた分布。値は必ず0以上で、自由度が小さいと右に大きく歪む",
      useCases: ["クロス集計表の独立性検定（性別と購買など）", "サイコロにイカサマがないかの適合度検定", "母分散の区間推定"],
      keyPoint: "期待値は自由度 df、分散は 2·df。自由度が増えるほど左右対称の正規分布に近づく",
      params: [
        { key: "df", label: "自由度 df", min: 1, max: 18, step: 1, default: 4 }
      ]
    },
    exponential: {
      name: "指数分布",
      en: "Exponential Distribution",
      type: "連続型（0以上）",
      formula: "f(x) = λ · exp(-λx)   (x ≥ 0)",
      summary:
        "ポアソン過程のイベントについて、次の1回までの待ち時間を表す分布",
      useCases: ["次の顧客が来店するまでの間隔", "電子部品が故障するまでの寿命モデル", "次の地震やアクセスまでの時間"],
      keyPoint: "これまでの待ち時間が今後の待ち時間に影響しない『無記憶性』を持つ",
      params: [
        { key: "lambda", label: "発生率 λ", min: 0.2, max: 2.5, step: 0.1, default: 0.8 }
      ]
    }
  };

  const TESTS_TABLE = [
    {
      name: "1標本 t検定",
      target: "1群の平均と基準値の比較",
      dataType: "量的データ（正規性）",
      example: "自社商品の平均内容量は表示の500gと差があるか？",
      alt: "ウィルコクソン符号付順位検定"
    },
    {
      name: "対応のある t検定",
      target: "同一対象の前後比較（2時点）",
      dataType: "量的データ（差の正規性）",
      example: "新トレーニング導入前と導入後で同じ被験者の記録は伸びたか？",
      alt: "ウィルコクソン符号付順位検定"
    },
    {
      name: "Welchの t検定（対応なし）",
      target: "独立した2群の平均比較",
      dataType: "量的データ（等分散不要）",
      example: "クラスAとクラスBで数学テストの平均点に差はあるか？",
      alt: "マン・ホイットニーのU検定"
    },
    {
      name: "一元配置分散分析（ANOVA）",
      target: "3群以上の平均比較",
      dataType: "量的データ（正規性）",
      example: "3種類の広告デザインで滞在時間に差はあるか？",
      alt: "クラスカル・ウォリス検定"
    },
    {
      name: "カイ二乗検定（独立性）",
      target: "カテゴリ間の関連・割合の差",
      dataType: "質的データ（クロス集計表）",
      example: "ボタン色A/Bでクリック率（CVR）に差はあるか？",
      alt: "フィッシャーの正確確率検定（少数時）"
    },
    {
      name: "無相関検定（ピアソン）",
      target: "2変数の直線関係の有意性",
      dataType: "量的 × 量的",
      example: "勉強時間とテスト得点の相関係数は偶然ではないと言えるか？",
      alt: "スピアマン順位相関係数の検定"
    }
  ];

  const METHOD_WIZARD = {
    start: {
      question: "Q1. データを使って、主に何を明らかにしたいですか？",
      options: [
        { id: "compare_means", title: "グループの平均や水準を比べたい", desc: "例：施策Aと施策Bの売上、薬の服用前後、3店舗の比較" },
        { id: "compare_ratios", title: "割合（比率）や件数の偏りを比べたい", desc: "例：A/Bテストのクリック率、性別と好みの関連、サイコロの偏り" },
        { id: "relation", title: "2つ以上の数値の関係・予測をしたい", desc: "例：広告費から売上を予測、気温とアイス売上の相関" }
      ]
    },
    compare_means: {
      question: "Q2. 比較するグループの数と対応関係は？",
      options: [
        { id: "res_paired_t", title: "同じ人の「前と後」を比較（2時点）", desc: "同一ユーザー・同一店舗のビフォーアフター" },
        { id: "res_welch_t", title: "別々の2グループを比較", desc: "例：男性vs女性、施策グループvs対照グループ" },
        { id: "res_anova", title: "3グループ以上をまとめて比較", desc: "例：3つの価格帯、4地域の平均売上比較" },
        { id: "res_nonparam", title: "極端な外れ値が多い / 順位データ", desc: "例：年収・滞在時間など大きく歪んだデータや5段階評価" }
      ]
    },
    compare_ratios: {
      question: "Q2. サンプルサイズ（期待度数）は十分ありますか？",
      options: [
        { id: "res_chisq", title: "十分ある（各マスの期待件数が5以上）", desc: "WebのA/Bテストや一般的なアンケート集計" },
        { id: "res_fisher", title: "サンプルが少ない（期待件数5未満のマスがある）", desc: "少人数の臨床試験やまれな事象のクロス表" }
      ]
    },
    relation: {
      question: "Q2. 知りたいのは「関係の強さ」ですか？「予測モデル」ですか？",
      options: [
        { id: "res_corr", title: "2つの数値の連動の強さを知りたい", desc: "直線関係の強さ（-1 〜 +1）を測る" },
        { id: "res_ols", title: "1つ以上の要因から「数値」を予測したい", desc: "例：広さと駅徒歩から家賃を予測する" },
        { id: "res_logistic", title: "要因から「Yes / No（確率）」を予測したい", desc: "例：顧客行動から解約する確率を予測する" }
      ]
    },
    results: {
      res_paired_t: {
        method: "対応のある t検定（Paired t-test）",
        summary: "同一対象の変化量（後 − 前）の平均が 0 と異なるかを検定する。個人差の影響を除けるため、対応なしより検出力が高い",
        caution: "差の分布が大きく歪んでいる場合は、ノンパラメトリック版の「ウィルコクソンの符号付順位検定」を選ぶ"
      },
      res_welch_t: {
        method: "Welch（ウェルチ）の t検定",
        summary: "独立した2群の平均差を比べる現代の標準手法。従来のスチューデントのt検定と違い、等分散性の仮定が要らない",
        caution: "p値に加え、効果量（Cohen's d）や平均差の95%信頼区間も確認する"
      },
      res_anova: {
        method: "一元配置分散分析（ANOVA）＋ 多重比較",
        summary: "3群以上をt検定で総当たりすると偽陽性（第1種の過誤）が膨らむ。まずANOVAで「どこかに差があるか」を検定し、Tukey法などで個別比較する",
        caution: "正規性が怪しい場合は「クラスカル・ウォリス検定」を使う"
      },
      res_nonparam: {
        method: "マン・ホイットニーのU検定 / クラスカル・ウォリス検定",
        summary: "データを数値ではなく「順位」に変換して比較するノンパラメトリック手法。年収のような外れ値やアンケート5段階評価に強い",
        caution: "2群ならマン・ホイットニーのU検定、3群以上ならクラスカル・ウォリス検定を選択"
      },
      res_chisq: {
        method: "カイ二乗検定（独立性検定） / 2群比率の z検定",
        summary: "クロス集計表の行と列に関連があるか（例：LPデザインAとBでCVRが異なるか）を判定する定番手法。2×2表では比率のz検定と数学的に一致する",
        caution: "A/Bテストで結果が出るまで毎日覗いて途中で止める『ピーキング』は偽陽性が急増するため、事前にサンプルサイズを決める"
      },
      res_fisher: {
        method: "フィッシャーの正確確率検定（Fisher's Exact Test）",
        summary: "カイ二乗近似を使わず、超幾何分布から正確なp値を直接計算する。データ数が少ないクロス集計表でも判定できる",
        caution: "サンプル数が十分に増えるとカイ二乗検定の結果とほぼ一致する"
      },
      res_corr: {
        method: "ピアソンの積率相関係数 r（外れ値があるならスピアマン順位相関 ρ）",
        summary: "2つの量的変数の直線的な関係の強さを -1〜+1 で数値化する。曲線（U字など）の関係は r≈0 になるため、必ず散布図を確認する",
        caution: "相関が高くても因果関係とは限らない。背後の交絡因子を疑う"
      },
      res_ols: {
        method: "単回帰分析 / 重回帰分析（最小二乗法：OLS）",
        summary: "説明変数 X から目的変数 Y を予測する数式 Y = a + b₁X₁ + b₂X₂ + … を作る。「他の条件を一定にしたとき」の各要因の影響も分かる",
        caution: "説明変数同士が強く相関する「多重共線性（VIFが高い状態）」があると係数が不安定になる"
      },
      res_logistic: {
        method: "ロジスティック回帰分析",
        summary: "購入する/しない、発症する/しないなど2値の確率（0〜100%）を予測するモデル。オッズ比で各要因が確率を何倍高めるかを解釈できる",
        caution: "評価は正解率だけでなく、不均衡データにも使える ROC-AUC や適合率・再現率も確認する"
      }
    }
  };

  const PITFALLS = [
    {
      num: "TRAP 01",
      title: "Y軸の省略（切り取りグラフ）",
      desc: "棒グラフの縦軸を 0 から始めず「98〜100」のように切り取ると、わずか 1% の差が 2倍以上に見える",
      example: "満足度 98.2% と 99.1% を縦軸 98% スタートで描くと、棒の高さが5倍以上に誇張される",
      tip: "チェック：棒グラフは Y軸が 0 始まりか確認する"
    },
    {
      num: "TRAP 02",
      title: "生存者バイアス",
      desc: "「生き残ったデータ」だけを集計し、脱落・消滅したデータを無視して真逆の結論を導く罠",
      example: "第二次大戦中、帰還した戦闘機の翼に弾痕が多く、翼を補強しようとした。統計学者ウォールドは「エンジンを撃たれた機体は帰還できていない」と見抜き、弾痕の少ないエンジン周辺の補強を指摘した",
      tip: "チェック：このデータに「含まれていない人・消えた事例」は誰か考える"
    },
    {
      num: "TRAP 03",
      title: "シンプソンのパラドックス",
      desc: "グループ別では常に A が優れるのに、全体で合算すると B が優れて見える逆転現象",
      example: "軽症・重症それぞれでは新薬Aの治癒率が高いのに、Aを重症患者に多く投与したため、全体平均では旧薬Bの治癒率が高く見える",
      tip: "チェック：背後の層（年代・重症度・難易度など）で層別集計する"
    },
    {
      num: "TRAP 04",
      title: "多重比較の罠（pハッキング）",
      desc: "有意水準 5% で20個の仮説を次々テストすると、全部デタラメでも「偶然1回は p < 0.05」が出る（1 - 0.95²⁰ ≈ 64%）",
      example: "20色のゼリービーンズとニキビの関連を調べ、たまたま p=0.03 だった「緑色のゼリービーンズが原因！」と大見出しで報道してしまう",
      tip: "チェック：検定の回数を確認し、ボンフェローニ補正や事前登録の有無を見る"
    },
    {
      num: "TRAP 05",
      title: "平均値の罠（外れ値と歪み）",
      desc: "一部の極端に大きい値（大富豪の年収やバズった1記事のPV）が平均値を引き上げ、実態とかけ離れた「平均像」を作る",
      example: "貯蓄額の「平均」が1,900万円でも、真ん中の人の「中央値」は1,100万円以下、というケースは珍しくない",
      tip: "チェック：平均値を見たら「中央値」と「ばらつき（標準偏差・IQR）」も見る"
    },
    {
      num: "TRAP 06",
      title: "統計的有意 ≠ 実務的に重要",
      desc: "サンプル数が100万件のように巨大だと、ほぼ無意味な 0.05% の差でも p < 0.001 で「統計的に有意」と判定される",
      example: "100万PVのA/Bテストで、ボタンの色を変えたら滞在時間が 0.4 秒だけ伸びて p = 0.0002。実装コストに見合う効果かは p値だけでは分からない",
      tip: "チェック：p値だけでなく「効果量（差の大きさ）」と「信頼区間の幅」で判断する"
    }
  ];

  const QUIZ_QUESTIONS = [
    // 記述統計
    {
      cat: "descriptive",
      catLabel: "記述統計",
      q: "10人の年収データに、年収10億円の社長が1人だけ加わりました。このとき最も大きく跳ね上がる代表値はどれですか？",
      choices: ["平均値（Mean）", "中央値（Median）", "最頻値（Mode）", "四分位範囲（IQR）"],
      answer: 0,
      explanation: "平均値は全数値を足して人数で割るため、極端な外れ値に強く引っ張られる。中央値や四分位範囲は順位に基づくため外れ値に頑健（ロバスト）"
    },
    {
      cat: "descriptive",
      catLabel: "記述統計",
      q: "標本データから母集団の分散を偏りなく推定する「不偏分散」を求めるとき、偏差の2乗和を何で割りますか？",
      choices: ["n（データ数）", "n - 1（自由度）", "n + 1", "√n"],
      answer: 1,
      explanation: "標本平均 x̄ を使うと、真の母平均 μ からのズレより必ず小さめに見積もられる。n - 1 で割って過小評価を補正し、期待値を母分散 σ² に一致させる"
    },
    {
      cat: "descriptive",
      catLabel: "記述統計",
      q: "平均点 60点・標準偏差 10点のテストで、80点を取った人の「偏差値」はいくつですか？",
      choices: ["60", "65", "70", "80"],
      answer: 2,
      explanation: "標準化スコア z = (80 - 60) / 10 = +2.0。偏差値は 50 + 10z なので 50 + 10 × 2 = 70"
    },
    {
      cat: "descriptive",
      catLabel: "記述統計",
      q: "データの4つの尺度のうち、「血液型（A, B, O, AB）」や「都道府県コード」が当てはまり、平均値を計算してはいけない尺度はどれですか？",
      choices: ["比例尺度", "間隔尺度", "順序尺度", "名義尺度"],
      answer: 3,
      explanation: "名義尺度は単なる分類ラベルで、大小関係も間隔も意味を持たない。集計には度数（カウント）や最頻値を使う"
    },
    // 確率・分布
    {
      cat: "probability",
      catLabel: "確率・分布",
      q: "正規分布において、平均 ± 2σ（標準偏差の2倍）の範囲に含まれるデータの割合はおおよそ何%ですか？",
      choices: ["約 68%", "約 80%", "約 95%", "約 99.7%"],
      answer: 2,
      explanation: "68-95-99.7 ルールと呼ばれ、±1σ に約68.3%、±2σ（正確には±1.96σで95.0%）に約95.4%、±3σ に約99.7% が収まる"
    },
    {
      cat: "probability",
      catLabel: "確率・分布",
      q: "「1時間あたり平均3回鳴る電話が、次の1時間にちょうど5回鳴る確率」のように、まれな事象の一定時間内の発生回数を表す分布はどれですか？",
      choices: ["ポアソン分布", "t分布", "カイ二乗分布", "一様分布"],
      answer: 0,
      explanation: "一定時間・一定空間にランダムに起こるイベントの「回数」はポアソン分布、「次の1回までの待ち時間」は指数分布"
    },
    {
      cat: "probability",
      catLabel: "確率・分布",
      q: "母集団の分布がどんなに歪んでいても（例：サイコロや指数分布）、そこから十分なサイズ n の標本を抽出して『標本平均』の分布を作ると正規分布に近づく、という定理は何ですか？",
      choices: ["ベイズの定理", "中心極限定理（CLT）", "シンプソンの定理", "最小二乗定理"],
      answer: 1,
      explanation: "中心極限定理（Central Limit Theorem）は推測統計の土台。標本平均は平均 μ、標準誤差 σ/√n の正規分布に近づく"
    },
    {
      cat: "probability",
      catLabel: "確率・分布",
      q: "有病率 1% の珍しい病気に対して、感度99%・特異度95%の検査で「陽性」と出ました。本当に病気である確率（事後確率）に最も近いのは？",
      choices: ["約 99%", "約 95%", "約 50%", "約 17%"],
      answer: 3,
      explanation: "10,000人中、患者100人（陽性99人）に対し、健康な9,900人の5%＝495人が偽陽性になる。陽性594人中の真の患者は 99/594 ≈ 16.7%。これがベイズの定理が示す「基準率の重要性」"
    },
    // 推測・検定
    {
      cat: "inference",
      catLabel: "推測・検定",
      q: "仮説検定における「p値 = 0.03」の正しい解釈はどれですか？",
      choices: [
        "帰無仮説が正しい確率が 3% である",
        "帰無仮説が正しいと仮定したとき、今回以上極端なデータが得られる確率が 3% である",
        "対立仮説が正しい確率が 97% である",
        "実験の再現率が 97% である"
      ],
      answer: 1,
      explanation: "p値は『差がない（H₀が真）世界で、今回ほど極端な結果が偶然起きる確率』。帰無仮説そのものが正しい確率ではない"
    },
    {
      cat: "inference",
      catLabel: "推測・検定",
      q: "仮説検定で「本当は差がない（帰無仮説が正しい）のに、誤って『有意差あり』と判定してしまう過ち」を何と呼びますか？",
      choices: ["第1種の過誤（偽陽性・αエラー）", "第2種の過誤（偽陰性・βエラー）", "標準誤差", "交絡バイアス"],
      answer: 0,
      explanation: "無実の人への有罪判決（冤罪）に相当するのが第1種の過誤（α）。逆に差があるのに見逃すのが第2種の過誤（β）"
    },
    {
      cat: "inference",
      catLabel: "推測・検定",
      q: "独立した2つのグループ（例：新UIと旧UI）の滞在時間の平均値を比較するとき、現代の統計実務で最も標準的に推奨される検定はどれですか？",
      choices: ["カイ二乗検定", "Welch（ウェルチ）の t検定", "相関係数の検定", "フィッシャーの正確確率検定"],
      answer: 1,
      explanation: "Welchのt検定は等分散性の仮定が要らず、等分散のときも性能がほとんど落ちないため第一選択として推奨される"
    },
    {
      cat: "inference",
      catLabel: "推測・検定",
      q: "母平均の「95%信頼区間が [52.0, 58.0] である」の統計学的に正確な意味はどれですか？",
      choices: [
        "全データの95%が 52.0〜58.0 の間に入っている",
        "真の母平均が 52.0〜58.0 にある確率は95%である",
        "同じ方法で標本抽出と区間作成を何度も繰り返せば、その95%の区間が真の母平均を含む",
        "次の1人の測定値が 52.0〜58.0 に入る確率が95%である"
      ],
      answer: 2,
      explanation: "頻度論では真の母平均は固定された定数で、ランダムに動くのは「標本から作った区間の側」。第4章の20回シミュレーションで確かめられる"
    },
    // 相関・回帰・罠
    {
      cat: "pitfalls",
      catLabel: "相関・回帰・罠",
      q: "「アイスクリームの売上」と「水難事故の発生件数」には強い正の相関があります。この関係を引き起こしている「気温」のような第3の変数を何と呼びますか？",
      choices: ["目的変数", "残差", "交絡因子（こうらくいんし）", "決定係数"],
      answer: 2,
      explanation: "両方の変数に影響して見せかけの相関（擬似相関）を生む第3の変数を「交絡因子（Confounder）」と呼ぶ"
    },
    {
      cat: "pitfalls",
      catLabel: "相関・回帰・罠",
      q: "相関係数 r = 0 に近いとき、必ず言えることはどれですか？",
      choices: [
        "2つの変数はまったく無関係である",
        "2つの変数の間に『直線的な』関係がほとんどない（U字などの曲線関係はあるかもしれない）",
        "外れ値が1つもない",
        "因果関係が存在しない"
      ],
      answer: 1,
      explanation: "ピアソンの相関係数 r は「直線関係」しか測れない。y = x² のような綺麗な放物線でも r = 0 になるため、必ず散布図を確認する"
    },
    {
      cat: "pitfalls",
      catLabel: "相関・回帰・罠",
      q: "グループ別に見ると常にAの方が勝っているのに、全グループを合算するとBの方が勝ってしまう現象を何と呼びますか？",
      choices: ["大数の法則", "生存者バイアス", "シンプソンのパラドックス", "回帰への平均"],
      answer: 2,
      explanation: "各層のサンプルサイズ（構成比）の偏りで層別結果と合算結果が逆転する有名な現象が、シンプソンのパラドックス"
    },
    {
      cat: "pitfalls",
      catLabel: "相関・回帰・罠",
      q: "単回帰分析で得られた「決定係数 R² = 0.64」の意味として適切なのはどれですか？",
      choices: [
        "データの 64% が外れ値である",
        "目的変数 Y のばらつき（変動）の 64% を、説明変数 X による回帰直線で説明できている",
        "予測が 64% の確率でぴったり一致する",
        "帰無仮説が正しい確率が 64% である"
      ],
      answer: 1,
      explanation: "決定係数 R²（0〜1）はモデルの当てはまりの良さを表す。単回帰分析では相関係数 r の2乗に等しい（0.8² = 0.64）"
    }
  ];

  const GLOSSARY = [
    { term: "母集団", en: "Population", cat: "基礎", desc: "本来知りたい対象全体。例：日本全国の有権者全員、工場で生産される全製品", formula: "パラメータ：μ, σ²" },
    { term: "標本（サンプル）", en: "Sample", cat: "基礎", desc: "母集団から実際に抽出して観測した一部のデータ。無作為抽出が原則", formula: "統計量：x̄, s² (サイズ n)" },
    { term: "記述統計", en: "Descriptive Statistics", cat: "記述統計", desc: "手元のデータを平均・標準偏差・グラフなどで要約し、特徴を整理する分野", formula: "要約・可視化" },
    { term: "推測統計", en: "Inferential Statistics", cat: "推測統計", desc: "標本データから確率論を用いて母集団の性質を推定・検定する分野", formula: "標本 → 母集団" },
    { term: "平均値", en: "Mean", cat: "記述統計", desc: "全データの合計を個数で割った値。バランスが良いが外れ値に弱い", formula: "x̄ = (1/n) Σ xᵢ" },
    { term: "中央値", en: "Median", cat: "記述統計", desc: "データを小さい順に並べたとき真ん中にくる値。外れ値の影響を受けにくい", formula: "第2四分位数 Q2" },
    { term: "最頻値", en: "Mode", cat: "記述統計", desc: "最も出現回数が多い値。名義尺度（カテゴリデータ）でも使える", formula: "argmax Count(x)" },
    { term: "分散", en: "Variance", cat: "記述統計", desc: "各データの平均からのズレ（偏差）を2乗して平均した値。散らばりの大きさを表す", formula: "σ² = (1/N) Σ (xᵢ - μ)²" },
    { term: "不偏分散", en: "Unbiased Variance", cat: "記述統計", desc: "標本から母分散を偏りなく推定するために n-1 で割る分散", formula: "s² = (1/(n-1)) Σ (xᵢ - x̄)²" },
    { term: "標準偏差", en: "Standard Deviation", cat: "記述統計", desc: "分散の正の平方根。元のデータと同じ単位（円、cm、点など）で散らばりを表せる", formula: "s = √s²" },
    { term: "四分位範囲（IQR）", en: "Interquartile Range", cat: "記述統計", desc: "上位25%（Q3）と下位25%（Q1）の差。箱ひげ図の「箱の長さ」に相当し、外れ値に強い", formula: "IQR = Q3 - Q1" },
    { term: "標準化（Zスコア）", en: "Standardization", cat: "記述統計", desc: "データから平均を引いて標準偏差で割る変換。平均0・標準偏差1になり、異なる尺度を比較できる", formula: "z = (x - μ) / σ" },
    { term: "偏差値", en: "T-score", cat: "記述統計", desc: "Zスコアを平均50・標準偏差10に変換した、日本でなじみの相対指標", formula: "偏差値 = 50 + 10z" },
    { term: "期待値", en: "Expected Value", cat: "確率・分布", desc: "各結果の値にその発生確率を掛けて足し合わせた、理論上の「平均的なリターン」", formula: "E[X] = Σ x · P(X=x)" },
    { term: "正規分布", en: "Normal Distribution", cat: "確率・分布", desc: "左右対称の釣り鐘型分布。68-95-99.7%ルールを持ち、統計学の理論の中心", formula: "X ~ N(μ, σ²)" },
    { term: "二項分布", en: "Binomial Distribution", cat: "確率・分布", desc: "成功確率 p の試行を n 回独立に行ったときの成功回数が従う離散確率分布", formula: "X ~ Bin(n, p)" },
    { term: "ポアソン分布", en: "Poisson Distribution", cat: "確率・分布", desc: "単位時間あたり平均 λ 回起こるまれな事象の発生回数を表す離散分布", formula: "X ~ Pois(λ)" },
    { term: "t分布", en: "Student's t-Distribution", cat: "確率・分布", desc: "母分散未知で少サンプルのときに使う、裾野の厚い左右対称分布。自由度が増えると正規分布に収束する", formula: "df = n - 1" },
    { term: "大数の法則", en: "Law of Large Numbers", cat: "確率・分布", desc: "試行回数 n を増やすほど、標本平均が真の期待値 μ に限りなく近づく法則", formula: "x̄ → μ (n → ∞)" },
    { term: "中心極限定理", en: "Central Limit Theorem", cat: "確率・分布", desc: "母集団の形によらず、十分なサイズ n の標本平均の分布が正規分布に近づく定理", formula: "x̄ ~ N(μ, σ²/n)" },
    { term: "ベイズの定理", en: "Bayes' Theorem", cat: "確率・分布", desc: "新しいデータ（証拠）を観測したとき、事前の確率（信念）を事後確率へ更新する公式", formula: "P(A|B) = P(B|A)P(A) / P(B)" },
    { term: "標準誤差（SE）", en: "Standard Error", cat: "推測統計", desc: "標本平均が標本抽出のたびにどれくらいブレるかを表す標準偏差", formula: "SE = s / √n" },
    { term: "信頼区間", en: "Confidence Interval", cat: "推測統計", desc: "母数の推定範囲。95%信頼区間とは「同じ手順を繰り返せば95%の確率で真の母数を含む区間」", formula: "x̄ ± t · (s / √n)" },
    { term: "帰無仮説・対立仮説", en: "Null / Alternative Hypothesis", cat: "推測統計", desc: "否定したい「差がない・効果がない」という仮説が帰無仮説 H₀、主張したい仮説が対立仮説 H₁", formula: "H₀ vs H₁" },
    { term: "p値", en: "p-value", cat: "推測統計", desc: "帰無仮説が正しいと仮定したとき、観測結果以上に極端なデータが出る確率。小さいほど H₀ に矛盾する", formula: "p < α で H₀ を棄却" },
    { term: "第1種・第2種の過誤", en: "Type I / II Error", cat: "推測統計", desc: "第1種（α）は「差がないのに差ありと言う偽陽性」、第2種（β）は「差があるのに見逃す偽陰性」", formula: "検出力 = 1 - β" },
    { term: "効果量", en: "Effect Size", cat: "推測統計", desc: "サンプルサイズに依存せず、差や関連の「実質的な大きさ」を表す指標（Cohen's d など）", formula: "d = (x̄₁ - x̄₂) / s_p" },
    { term: "相関係数", en: "Correlation Coefficient", cat: "相関・回帰", desc: "2変数の直線的な関係の強さと向きを -1〜+1 で表す指標", formula: "r = Cov(X,Y) / (s_x · s_y)" },
    { term: "擬似相関・交絡因子", en: "Spurious Correlation", cat: "相関・回帰", desc: "直接の因果がないのに、第3の変数（交絡因子）の影響で見せかけの相関が現れること", formula: "Z → X かつ Z → Y" },
    { term: "最小二乗法（OLS）", en: "Ordinary Least Squares", cat: "相関・回帰", desc: "実測値と回帰直線のズレ（残差）の2乗和が最小になるよう傾きと切片を決める方法", formula: "min Σ (yᵢ - ŷᵢ)²" },
    { term: "決定係数（R²）", en: "Coefficient of Determination", cat: "相関・回帰", desc: "目的変数の全変動のうち、回帰モデルで説明できた割合（0〜1）。高いほど当てはまりが良い", formula: "R² = 1 - SS_res / SS_tot" },
    { term: "多重共線性", en: "Multicollinearity", cat: "相関・回帰", desc: "重回帰分析で説明変数同士が強く相関し、回帰係数の推定値が不安定になる問題", formula: "指標：VIF > 10 に注意" }
  ];

  const SAMPLE_DATASETS = {
    exam: {
      label: "テスト得点（30名）",
      values: "45, 52, 55, 58, 60, 61, 63, 64, 65, 66, 67, 68, 68, 69, 70, 71, 72, 72, 73, 74, 75, 76, 78, 79, 81, 83, 85, 88, 91, 96"
    },
    income: {
      label: "年収データ（外れ値あり・万円）",
      values: "310, 340, 360, 380, 400, 410, 420, 440, 450, 470, 490, 510, 540, 580, 620, 680, 750, 890, 1450, 3200"
    },
    sales: {
      label: "カフェ1日売上（千円）",
      values: "82, 88, 91, 95, 97, 101, 104, 105, 108, 112, 115, 118, 121, 124, 129, 134, 142, 148, 156, 165"
    }
  };

  const VIDEOS = [
    {
      id: "00-atlas-overview",
      num: "01",
      section: "hero",
      chapter: "導入",
      title: "統計学の全体マップ（17秒ダイジェスト）",
      desc: "データの要約・確率分布・推定検定・回帰予測・罠回避までの5ステップを一望する",
      duration: "0:17",
      src: "./videos/00-atlas-overview.mp4",
      poster: "./videos/posters/00-atlas-overview.jpg",
      tags: "動画 全体像 導入 入門 ロードマップ 概要"
    },
    {
      id: "01-descriptive-vs-inferential",
      num: "02",
      section: "overview",
      chapter: "第1章",
      title: "記述統計と推測統計の2本柱",
      desc: "手元の40人をまとめる記述統計と、標本から全国を推し量る推測統計の違いを比較",
      duration: "0:17",
      src: "./videos/01-descriptive-vs-inferential.mp4",
      poster: "./videos/posters/01-descriptive-vs-inferential.jpg",
      tags: "動画 記述統計 推測統計 母集団 標本"
    },
    {
      id: "02-population-sampling",
      num: "03",
      section: "overview",
      chapter: "第1章",
      title: "無作為抽出 vs 偏った抽出（選択バイアス）",
      desc: "母集団の一部だけを偏って集めると平均が大きく外れる仕組みをランダム抽出と対比",
      duration: "0:17",
      src: "./videos/02-population-sampling.mp4",
      poster: "./videos/posters/02-population-sampling.jpg",
      tags: "動画 無作為抽出 サンプリング 選択バイアス 母集団 標本"
    },
    {
      id: "03-four-scales",
      num: "04",
      section: "overview",
      chapter: "第1章",
      title: "データの4つの尺度（名義・順序・間隔・比例）",
      desc: "なぜ「20℃は10℃の2倍」ではないのか。尺度ごとの計算ルールを一覧で整理",
      duration: "0:17",
      src: "./videos/03-four-scales.mp4",
      poster: "./videos/posters/03-four-scales.jpg",
      tags: "動画 尺度 名義 順序 間隔 比例 スティーヴンズ"
    },
    {
      id: "04-mean-median-outlier",
      num: "05",
      section: "descriptive",
      chapter: "第2章",
      title: "外れ値で動く平均値、動かない中央値",
      desc: "10人目の年収が5,000万円へ跳ね上がるとき、平均と中央値がどう乖離するかを追跡",
      duration: "0:17",
      src: "./videos/04-mean-median-outlier.mp4",
      poster: "./videos/posters/04-mean-median-outlier.jpg",
      tags: "動画 平均値 中央値 外れ値 年収 代表値"
    },
    {
      id: "05-variance-sd",
      num: "06",
      section: "descriptive",
      chapter: "第2章",
      title: "分散と標準偏差：偏差を2乗する理由",
      desc: "同じ平均60点の2クラスを比較し、偏差を正方形の面積として合計する意味を可視化",
      duration: "0:17",
      src: "./videos/05-variance-sd.mp4",
      poster: "./videos/posters/05-variance-sd.jpg",
      tags: "動画 分散 標準偏差 偏差 ばらつき 散布度"
    },
    {
      id: "06-unbiased-n-minus-1",
      num: "07",
      section: "descriptive",
      chapter: "第2章",
      title: "なぜ不偏分散は n−1 で割るのか？",
      desc: "nで割ると母分散を過小評価し、自由度 n−1 で割ると真値 σ² に収束する500回実験",
      duration: "0:17",
      src: "./videos/06-unbiased-n-minus-1.mp4",
      poster: "./videos/posters/06-unbiased-n-minus-1.jpg",
      tags: "動画 不偏分散 自由度 n-1 母分散"
    },
    {
      id: "07-boxplot-zscore",
      num: "08",
      section: "descriptive",
      chapter: "第2章",
      title: "箱ひげ図と標準化・偏差値の仕組み",
      desc: "Q1・中央値・Q3・IQR・外れ値の読み方と、得点をZスコア・偏差値へ変換する流れ",
      duration: "0:17",
      src: "./videos/07-boxplot-zscore.mp4",
      poster: "./videos/posters/07-boxplot-zscore.jpg",
      tags: "動画 箱ひげ図 IQR 四分位範囲 Zスコア 標準化 偏差値"
    },
    {
      id: "08-normal-distribution",
      num: "09",
      section: "probability",
      chapter: "第3章",
      title: "正規分布と 68–95–99.7% ルール",
      desc: "平均 μ と標準偏差 σ で釣鐘型が動く様子と、±1σ・±2σ・±3σ の面積ルールを図解",
      duration: "0:17",
      src: "./videos/08-normal-distribution.mp4",
      poster: "./videos/posters/08-normal-distribution.jpg",
      tags: "動画 正規分布 ガウス分布 68-95-99.7 標準偏差"
    },
    {
      id: "09-binomial-distribution",
      num: "10",
      section: "probability",
      chapter: "第3章",
      title: "二項分布と正規近似",
      desc: "成功確率 p と試行回数 n を動かすと離散バーが移動し、n増で正規分布に重なる",
      duration: "0:17",
      src: "./videos/09-binomial-distribution.mp4",
      poster: "./videos/posters/09-binomial-distribution.jpg",
      tags: "動画 二項分布 ベルヌーイ試行 成功確率 正規近似"
    },
    {
      id: "10-poisson-distribution",
      num: "11",
      section: "probability",
      chapter: "第3章",
      title: "ポアソン分布：まれな出来事の発生回数",
      desc: "ランダム到着のタイムラインから回数分布を作り、平均＝分散＝λ の性質を体感",
      duration: "0:17",
      src: "./videos/10-poisson-distribution.mp4",
      poster: "./videos/posters/10-poisson-distribution.jpg",
      tags: "動画 ポアソン分布 発生回数 ラムダ 希少事象"
    },
    {
      id: "11-t-distribution",
      num: "12",
      section: "probability",
      chapter: "第3章",
      title: "t分布：少サンプルと厚い裾野",
      desc: "自由度 df が小さいときの厚い裾野が、df=30 に向かって標準正規へ収束する様子",
      duration: "0:17",
      src: "./videos/11-t-distribution.mp4",
      poster: "./videos/posters/11-t-distribution.jpg",
      tags: "動画 t分布 自由度 裾野 少サンプル t検定"
    },
    {
      id: "12-chisq-distribution",
      num: "13",
      section: "probability",
      chapter: "第3章",
      title: "カイ二乗分布：標準正規の2乗和",
      desc: "0以上の歪んだ曲線が、自由度 df の増加とともに右へ広がり対称形に近づく変化",
      duration: "0:17",
      src: "./videos/12-chisq-distribution.mp4",
      poster: "./videos/posters/12-chisq-distribution.jpg",
      tags: "動画 カイ二乗分布 独立性検定 適合度検定 自由度"
    },
    {
      id: "13-exponential-distribution",
      num: "14",
      section: "probability",
      chapter: "第3章",
      title: "指数分布：待ち時間と無記憶性",
      desc: "イベント間隔を表す指数分布で、2分待った後の残り時間分布が変わらない無記憶性を図解",
      duration: "0:17",
      src: "./videos/13-exponential-distribution.mp4",
      poster: "./videos/posters/13-exponential-distribution.jpg",
      tags: "動画 指数分布 待ち時間 無記憶性 寿命モデル"
    },
    {
      id: "14-lln-and-clt",
      num: "15",
      section: "probability",
      chapter: "第3章",
      title: "大数の法則 ＆ 中心極限定理（CLT）",
      desc: "サイコロ平均の収束と、歪んだ母集団の標本平均が正規分布に変わる劇的な瞬間",
      duration: "0:17",
      src: "./videos/14-lln-and-clt.mp4",
      poster: "./videos/posters/14-lln-and-clt.jpg",
      tags: "動画 大数の法則 中心極限定理 CLT 標本平均 正規分布"
    },
    {
      id: "15-bayes-paradox",
      num: "16",
      section: "probability",
      chapter: "第3章",
      title: "ベイズの定理と検査陽性のパラドックス",
      desc: "1万人グリッドで真陽性99人 vs 偽陽性495人を対比し、事後確率16.7%の理由を直感理解",
      duration: "0:17",
      src: "./videos/15-bayes-paradox.mp4",
      poster: "./videos/posters/15-bayes-paradox.jpg",
      tags: "動画 ベイズの定理 条件付き確率 偽陽性 感度 特異度 有病率"
    },
    {
      id: "16-confidence-interval",
      num: "17",
      section: "inference",
      chapter: "第4章",
      title: "95%信頼区間の正体（20回抽出実験）",
      desc: "真値 μ を固定して20回区間を作り、的中・外れと90%/99%での幅の変化を観察",
      duration: "0:17",
      src: "./videos/16-confidence-interval.mp4",
      poster: "./videos/posters/16-confidence-interval.jpg",
      tags: "動画 信頼区間 95%信頼区間 区間推定 母平均"
    },
    {
      id: "17-hypothesis-pvalue",
      num: "18",
      section: "inference",
      chapter: "第4章",
      title: "仮説検定の5ステップと p値 の直感",
      desc: "帰無仮説 H₀ の分布上で両側5%棄却域と観測値 z=+2.35 の外側面積（p値）を可視化",
      duration: "0:17",
      src: "./videos/17-hypothesis-pvalue.mp4",
      poster: "./videos/posters/17-hypothesis-pvalue.jpg",
      tags: "動画 仮説検定 p値 帰無仮説 対立仮説 有意水準 棄却域"
    },
    {
      id: "18-type1-type2-error",
      num: "19",
      section: "inference",
      chapter: "第4章",
      title: "第1種・第2種の過誤と検出力（α・β）",
      desc: "判定閾値による α と β のトレードオフと、サンプル数増で検出力 1−β が伸びる仕組み",
      duration: "0:17",
      src: "./videos/18-type1-type2-error.mp4",
      poster: "./videos/posters/18-type1-type2-error.jpg",
      tags: "動画 第1種の過誤 第2種の過誤 検出力 偽陽性 偽陰性 サンプルサイズ"
    },
    {
      id: "19-choosing-tests",
      num: "20",
      section: "inference",
      chapter: "第4章",
      title: "代表的な仮説検定の使い分け4パターン",
      desc: "Welchのt検定・対応のあるt検定・ANOVA・カイ二乗検定の適用場面を4象限で整理",
      duration: "0:17",
      src: "./videos/19-choosing-tests.mp4",
      poster: "./videos/posters/19-choosing-tests.jpg",
      tags: "動画 t検定 Welch ANOVA 分散分析 カイ二乗検定 使い分け"
    },
    {
      id: "20-correlation-patterns",
      num: "21",
      section: "correlation",
      chapter: "第5章",
      title: "相関係数 r と非線形・外れ値の罠",
      desc: "正の相関・負の相関からU字型（r=0!）・外れ値1点の暴走（r=+0.88）まで連続変形",
      duration: "0:17",
      src: "./videos/20-correlation-patterns.mp4",
      poster: "./videos/posters/20-correlation-patterns.jpg",
      tags: "動画 相関係数 散布図 非線形 U字 外れ値"
    },
    {
      id: "21-spurious-confounder",
      num: "22",
      section: "correlation",
      chapter: "第5章",
      title: "相関 ≠ 因果：交絡因子と擬似相関",
      desc: "アイス売上と水難事故の背後に潜む「気温（交絡因子）」とRCTランダム割付の役割",
      duration: "0:17",
      src: "./videos/21-spurious-confounder.mp4",
      poster: "./videos/posters/21-spurious-confounder.jpg",
      tags: "動画 擬似相関 交絡因子 因果関係 RCT ランダム化比較試験"
    },
    {
      id: "22-ols-regression",
      num: "23",
      section: "correlation",
      chapter: "第5章",
      title: "最小二乗法（OLS）と決定係数 R²",
      desc: "回転する直線で残差の正方形面積が最小になる瞬間と、決定係数 R² の意味を視覚化",
      duration: "0:17",
      src: "./videos/22-ols-regression.mp4",
      poster: "./videos/posters/22-ols-regression.jpg",
      tags: "動画 回帰分析 最小二乗法 OLS 残差 決定係数 R2"
    },
    {
      id: "23-multiple-logistic-regression",
      num: "24",
      section: "correlation",
      chapter: "第5章",
      title: "重回帰・多重共線性・ロジスティック回帰",
      desc: "複数要因の重みとVIF警告、さらにYes/No確率を予測するS字シグモイド曲線を解説",
      duration: "0:17",
      src: "./videos/23-multiple-logistic-regression.mp4",
      poster: "./videos/posters/23-multiple-logistic-regression.jpg",
      tags: "動画 重回帰 多重共線性 VIF ロジスティック回帰 シグモイド"
    },
    {
      id: "24-ab-testing-practice",
      num: "25",
      section: "lab",
      chapter: "第6章",
      title: "実務のA/Bテスト検定とピーキングの罠",
      desc: "2群比率のz検定によるCVR比較と、毎日覗いて止めるピーキングの偽陽性リスクを解説",
      duration: "0:17",
      src: "./videos/24-ab-testing-practice.mp4",
      poster: "./videos/posters/24-ab-testing-practice.jpg",
      tags: "動画 A/Bテスト ABテスト CVR z検定 ピーキング 実験室"
    },
    {
      id: "25-reading-data-distribution",
      num: "26",
      section: "lab",
      chapter: "第6章",
      title: "手元データの健康診断：4指標チェック",
      desc: "ヒストグラム・箱ひげ図・平均vs中央値・歪度を連動させ、検定前のデータ診断を実践",
      duration: "0:17",
      src: "./videos/25-reading-data-distribution.mp4",
      poster: "./videos/posters/25-reading-data-distribution.jpg",
      tags: "動画 ヒストグラム 箱ひげ図 歪度 データ分析 EDA 実験室"
    },
    {
      id: "26-pitfalls-axis-survivorship",
      num: "27",
      section: "guide",
      chapter: "第7章",
      title: "落とし穴①②：Y軸カット ＆ 生存者バイアス",
      desc: "98%始まりの棒グラフを0始まりに戻す瞬間と、帰還戦闘機の弾痕に隠れた脱落データ",
      duration: "0:17",
      src: "./videos/26-pitfalls-axis-survivorship.mp4",
      poster: "./videos/posters/26-pitfalls-axis-survivorship.jpg",
      tags: "動画 落とし穴 罠 Y軸 切り取りグラフ 生存者バイアス"
    },
    {
      id: "27-pitfalls-simpson-phacking",
      num: "28",
      section: "guide",
      chapter: "第7章",
      title: "落とし穴③④：シンプソン ＆ 多重比較",
      desc: "層別では右肩上がりなのに合算で逆転する現象と、20回検定で64%誤爆するpハッキング",
      duration: "0:17",
      src: "./videos/27-pitfalls-simpson-phacking.mp4",
      poster: "./videos/posters/27-pitfalls-simpson-phacking.jpg",
      tags: "動画 落とし穴 シンプソンのパラドックス 多重比較 pハッキング ボンフェローニ"
    },
    {
      id: "28-pitfalls-significance-vs-effect",
      num: "29",
      section: "guide",
      chapter: "第7章",
      title: "落とし穴⑤⑥：平均値の罠 ＆ 有意 ≠ 重要",
      desc: "平均貯蓄と中央値の乖離、およびn=100万で0.4秒差がp=0.0002になる効果量の重要性",
      duration: "0:17",
      src: "./videos/28-pitfalls-significance-vs-effect.mp4",
      poster: "./videos/posters/28-pitfalls-significance-vs-effect.jpg",
      tags: "動画 落とし穴 平均値の罠 効果量 統計的有意 実務的重要性"
    },
    {
      id: "29-statistics-review-map",
      num: "30",
      section: "quiz-glossary",
      chapter: "第8章",
      title: "統計学の総復習：データから意思決定まで",
      desc: "尺度確認から記述・分布・推定検定・回帰・罠チェックまで全8章の知識を1本につなぐ",
      duration: "0:17",
      src: "./videos/29-statistics-review-map.mp4",
      poster: "./videos/posters/29-statistics-review-map.jpg",
      tags: "動画 総復習 まとめ 意思決定 クイズ 辞書"
    }
  ];

  const SEARCH_SECTIONS = [
    { title: "解説動画ライブラリ（全30本・全章対応）", anchor: "#video-library", tags: "動画 ムービー ビデオ 解説 アニメーション プレイリスト" },
    { title: "第1章：統計学の全体像（記述統計 vs 推測統計・4つの尺度）", anchor: "#overview", tags: "記述統計 推測統計 母集団 標本 名義 順序 間隔 比例 尺度" },
    { title: "第2章：記述統計（平均・中央値・外れ値実験・標準偏差・偏差値計算）", anchor: "#descriptive", tags: "平均値 中央値 最頻値 外れ値 分散 不偏分散 標準偏差 箱ひげ図 偏差値 Zスコア 標準化" },
    { title: "第3章：確率と6大確率分布・ベイズの定理シミュレーター", anchor: "#probability", tags: "正規分布 二項分布 ポアソン分布 t分布 カイ二乗分布 指数分布 大数の法則 中心極限定理 ベイズ PCR" },
    { title: "第4章：推測統計（95%信頼区間実験・仮説検定・p値・第1種/第2種の過誤）", anchor: "#inference", tags: "信頼区間 点推定 区間推定 仮説検定 帰無仮説 対立仮説 p値 有意水準 過誤 検出力 効果量 t検定 ANOVA" },
    { title: "第5章：相関と回帰分析（相関係数・擬似相関・最小二乗法・決定係数）", anchor: "#correlation", tags: "相関 因果 擬似相関 交絡因子 単回帰 重回帰 最小二乗法 決定係数 R2 ロジスティック 多重共線性" },
    { title: "第6章：動く統計学実験室（CLT / 散布図回帰 / A/Bテスト / データ計算機）", anchor: "#lab", tags: "シミュレーター 中心極限定理 散布図 回帰直線 ABテスト CVR 有意差 計算機 ヒストグラム 箱ひげ図" },
    { title: "第7章：統計手法診断ウィザード ＆ 統計の6つの落とし穴", anchor: "#guide", tags: "手法選び フローチャート 生存者バイアス シンプソンのパラドックス pハッキング Y軸 罠" },
    { title: "第8章：理解度チェック4択クイズ（16問）＆ 用語ミニ辞書（32語）", anchor: "#quiz-glossary", tags: "クイズ テスト 問題 演習 用語 辞書 検索" }
  ];

  return {
    DISTRIBUTIONS,
    TESTS_TABLE,
    METHOD_WIZARD,
    PITFALLS,
    QUIZ_QUESTIONS,
    GLOSSARY,
    SAMPLE_DATASETS,
    VIDEOS,
    SEARCH_SECTIONS
  };
})();
