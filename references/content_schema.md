# Content JSON Schema

Create one JSON file for the generator script.

```json
{
  "title_cn": "广亚智慧与专业成长",
  "subtitle_cn": "——以王广亚教育理念为中心",
  "title_en": "Guangya Wisdom and Computer Talent Cultivation",
  "author_en": "Liang Jiawen",
  "unit_cn": "郑州升达经贸管理学院 信息工程学院，河南郑州 451191",
  "unit_en": "School of Information Engineering, Zhengzhou Shengda University of Economics, Business and Management, Zhengzhou 451191, Henan, China",
  "abstract_cn": "100-300字中文摘要。",
  "keywords_cn": ["王广亚", "应用型教育", "计算机人才培养"],
  "abstract_en": "Corresponding English abstract.",
  "keywords_en": ["Wang Guangya", "application-oriented education", "computer talent cultivation"],
  "clc": "G642；TP3",
  "paragraphs": [
    {"text": "一、一级标题", "heading": true},
    {"text": "正文段落。", "heading": false}
  ],
  "references": [
    "[1] 王广亚.升达与我[M].郑州：河南人民出版社，2003."
  ]
}
```

## Freshness Rules

Each new use should rewrite the content. Do not copy prior generated paragraphs wholesale. Keep the core course knowledge, but vary examples, structure, and wording.

`title_cn` is the cover title and must fit on one line. Keep it within 16 Chinese-character visual width. Put longer scope wording in `subtitle_cn`, not in `title_cn`.

Content grounding rules:

- Use the template sample as the model: the paper should analyze Wang Guangya/Guangya Wisdom ideas and then discuss meaning or practice paths.
- Start from course knowledge points, not from generic computer-major claims. The major may be used as a practical lens after the source concept is established.
- The title and abstract should contain or clearly imply 王广亚、广亚智慧、升达精神、劳动教育、养成教育, or 应用型教育.
- Body sections should repeatedly return to concrete source anchors such as 艰苦办学、劳动教育、养成教育、应用型高校、升达精神、“伦理·创新·品质·绩效”、做人第一、勤俭朴实、立志持志守志.
- Reject drafts where deleting “广亚智慧/王广亚/升达” would leave an ordinary professional-development essay.

Recommended topics:

- 王广亚教育理念与应用型人才培养
- 王广亚精神与新时代大学生专业成长
- 广亚智慧与计算机专业学习中的养成教育
- 伦理、创新、品质、绩效在大学生专业成长中的价值
- 升达精神与新时代大学生养成教育
- 勤俭朴实、自力更生与大学生实践能力培养
- 王广亚劳动教育思想的内涵与实践路径
