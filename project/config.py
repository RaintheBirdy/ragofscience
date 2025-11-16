GRAPH_TEMPLATE = {
    # ===== 基础定义：desc（有 desc 的五类） =====
    'desc_substance': {
        'slots': ['substance'],
        'question': '什么是%substance%？/ %substance%的定义是什么？',
        'cypher': "MATCH (n:substance) WHERE n.name='%substance%' RETURN n.desc AS RES",
        'answer': '【%substance%】的定义：%RES%',
    },
    'desc_creature': {
        'slots': ['creature'],
        'question': '什么是%creature%？/ %creature%的定义是什么？',
        'cypher': "MATCH (n:creature) WHERE n.name='%creature%' RETURN n.desc AS RES",
        'answer': '【%creature%】的定义：%RES%',
    },
    'desc_celeste': {
        'slots': ['celeste'],
        'question': '什么是%celeste%？/ %celeste%的定义是什么？',
        'cypher': "MATCH (n:celeste) WHERE n.name='%celeste%' RETURN n.desc AS RES",
        'answer': '【%celeste%】的定义：%RES%',
    },
    'desc_scienceofmatter': {
        'slots': ['scienceofmatter'],
        'question': '什么是%scienceofmatter%？/ %scienceofmatter%的定义是什么？',
        'cypher': "MATCH (n:scienceofmatter) WHERE n.name='%scienceofmatter%' RETURN n.desc AS RES",
        'answer': '【%scienceofmatter%】的定义：%RES%',
    },
    'desc_technology': {
        'slots': ['technology'],
        'question': '什么是%technology%？/ %technology%的定义是什么？',
        'cypher': "MATCH (n:technology) WHERE n.name='%technology%' RETURN n.desc AS RES",
        'answer': '【%technology%】的定义：%RES%',
    },

    # ===== Experiment / Project 的步骤与结论 =====
    'experiment_step': {
        'slots': ['experiment'],
        'question': '实验%experiment%的步骤是什么？',
        'cypher': "MATCH (n:experiment) WHERE n.name='%experiment%' RETURN n.step AS RES",
        'answer': '实验【%experiment%】的步骤：%RES%',
    },
    'experiment_conclusion': {
        'slots': ['experiment'],
        'question': '实验%experiment%的结论是什么？',
        'cypher': "MATCH (n:experiment) WHERE n.name='%experiment%' RETURN n.conclusion AS RES",
        'answer': '实验【%experiment%】的结论：%RES%',
    },
    'project_step': {
        'slots': ['project'],
        'question': '项目%project%的步骤是什么？',
        'cypher': "MATCH (n:project) WHERE n.name='%project%' RETURN n.step AS RES",
        'answer': '项目【%project%】的步骤：%RES%',
    },
    'project_conclusion': {
        'slots': ['project'],
        'question': '项目%project%的结论是什么？',
        'cypher': "MATCH (n:project) WHERE n.name='%project%' RETURN n.conclusion AS RES",
        'answer': '项目【%project%】的结论：%RES%',
    },

    # ===== Experiment / Project 需要什么（NEED -> Instruction/Substance）=====
    'experiment_need': {
        'slots': ['experiment'],
        'question': '实验%experiment%需要哪些器材/物质？',
        'cypher': """
            MATCH (e:experiment {name:'%experiment%'})-[:NEED]->(m)
            WITH COLLECT(DISTINCT CASE WHEN m:instruction THEN m.name END) AS insNames,
                 COLLECT(DISTINCT CASE WHEN m:substance   THEN m.name END) AS subNames
            RETURN SUBSTRING(REDUCE(s='', x IN [x IN insNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES1,
                   SUBSTRING(REDUCE(s='', x IN [x IN subNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES2
        """,
        'answer': '实验【%experiment%】需要的器材：%RES1%。\n需要的物质：%RES2%',
    },
    'project_need': {
        'slots': ['project'],
        'question': '项目%project%需要哪些器材/物质？',
        'cypher': """
            MATCH (p:project {name:'%project%'})-[:NEED]->(m)
            WITH COLLECT(DISTINCT CASE WHEN m:instruction THEN m.name END) AS insNames,
                 COLLECT(DISTINCT CASE WHEN m:substance   THEN m.name END) AS subNames
            RETURN SUBSTRING(REDUCE(s='', x IN [x IN insNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES1,
                   SUBSTRING(REDUCE(s='', x IN [x IN subNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES2
        """,
        'answer': '项目【%project%】需要的器材：%RES1%。\n需要的物质：%RES2%',
    },

    # ===== 反向：某器材/物质被哪些实验或项目需要 =====
    'instruction_used_by': {
        'slots': ['instruction'],
        'question': '器材%instruction%用于哪些实验或项目？',
        'cypher': """
            MATCH (x)-[:NEED]->(i:instruction {name:'%instruction%'})
            WITH COLLECT(DISTINCT CASE WHEN x:experiment THEN x.name END) AS expNames,
                 COLLECT(DISTINCT CASE WHEN x:project   THEN x.name END) AS projNames
            RETURN SUBSTRING(REDUCE(s='', x IN [x IN expNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES1,
                   SUBSTRING(REDUCE(s='', x IN [x IN projNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES2
        """,
        'answer': '使用器材【%instruction%】的实验：%RES1%。\n使用该器材的项目：%RES2%',
    },
    'substance_used_by': {
        'slots': ['substance'],
        'question': '物质%substance%被哪些实验或项目需要？',
        'cypher': """
            MATCH (x)-[:NEED]->(s:substance {name:'%substance%'})
            WITH COLLECT(DISTINCT CASE WHEN x:experiment THEN x.name END) AS expNames,
                 COLLECT(DISTINCT CASE WHEN x:project   THEN x.name END) AS projNames
            RETURN SUBSTRING(REDUCE(s='', x IN [x IN expNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES1,
                   SUBSTRING(REDUCE(s='', x IN [x IN projNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES2
        """,
        'answer': '需要物质【%substance%】的实验：%RES1%。\n需要该物质的项目：%RES2%',
    },

    # ===== Experiment 的知识点（LEARNINGPOINT -> 多类型）=====
    'experiment_learningpoints': {
        'slots': ['experiment'],
        'question': '实验%experiment%涉及哪些知识点？',
        'cypher': """
            MATCH (e:experiment {name:'%experiment%'})-[:LEARNINGPOINT]->(m)
            WITH COLLECT(DISTINCT CASE WHEN m:substance       THEN m.name END) AS subNames,
                 COLLECT(DISTINCT CASE WHEN m:creature        THEN m.name END) AS creNames,
                 COLLECT(DISTINCT CASE WHEN m:celeste         THEN m.name END) AS celNames,
                 COLLECT(DISTINCT CASE WHEN m:earth           THEN m.name END) AS earthNames,
                 COLLECT(DISTINCT CASE WHEN m:scienceOfMatter THEN m.name END) AS somNames,
                 COLLECT(DISTINCT CASE WHEN m:organ           THEN m.name END) AS orgNames,
                 COLLECT(DISTINCT CASE WHEN m:technology      THEN m.name END) AS techNames
            RETURN SUBSTRING(REDUCE(s='', x IN [x IN subNames   WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES1,
                   SUBSTRING(REDUCE(s='', x IN [x IN creNames   WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES2,
                   SUBSTRING(REDUCE(s='', x IN [x IN celNames   WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES3,
                   SUBSTRING(REDUCE(s='', x IN [x IN earthNames WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES4,
                   SUBSTRING(REDUCE(s='', x IN [x IN somNames   WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES5,
                   SUBSTRING(REDUCE(s='', x IN [x IN orgNames   WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES6,
                   SUBSTRING(REDUCE(s='', x IN [x IN techNames  WHERE x IS NOT NULL] | s + '、' + x), 1) AS RES7
        """,
        'answer': '实验【%experiment%】涉及：\n物质：%RES1%\n生物：%RES2%\n天体：%RES3%\n地球类实体：%RES4%\n物理类实体：%RES5%\n器官：%RES6%\n技术：%RES7%',
    },

    # ===== 物质的变化（Substance -[:CHANGE]-> Substance）=====
    'substance_change_to': {
        'slots': ['substance'],
        'question': '物质%substance%会发生哪些变化/可以变成什么？',
        'cypher': """
            MATCH (:substance {name:'%substance%'})-[:CHANGE]->(b:Substance)
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT b.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '【%substance%】可能变化为：%RES%',
    },
    'substance_change_from': {
        'slots': ['substance'],
        'question': '哪些物质可以变化为%substance%？',
        'cypher': """
            MATCH (a:substance)-[:CHANGE]->(:substance {name:'%substance%'})
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT a.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '可能变化为【%substance%】的物质：%RES%',
    },

    # ===== 生物的摄食关系（Creature -[:EAT]-> Creature）=====
    'creature_eats': {
        'slots': ['creature'],
        'question': '生物%creature%以什么为食？',
        'cypher': """
            MATCH (:creature {name:'%creature%'})-[:EAT]->(m:creature)
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT m.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '【%creature%】以这些生物为食：%RES%',
    },
    'creature_eaten_by': {
        'slots': ['creature'],
        'question': '哪些生物以%creature%为食？',
        'cypher': """
            MATCH (m:creature)-[:EAT]->(:creature {name:'%creature%'})
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT m.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '以【%creature%】为食的生物：%RES%',
    },

    # ===== 天体的“planet”关系（Celeste -[:PLANET]-> Celeste）=====
    'celeste_orbits': {
        'slots': ['celeste'],
        'question': '天体%celeste%围绕哪些天体运行？',
        'cypher': """
            MATCH (:celeste {name:'%celeste%'})-[:PLANET]->(m:celeste)
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT m.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '【%celeste%】围绕以下天体运行：%RES%',
    },
    'celeste_orbited_by': {
        'slots': ['celeste'],
        'question': '有哪些天体围绕%celeste%运行？',
        'cypher': """
            MATCH (m:celeste)-[:PLANET]->(:celeste {name:'%celeste%'})
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT m.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '围绕【%celeste%】运行的天体：%RES%',
    },

    # ===== 地球类实体的相关关系（Earth -[:RELATED]- Earth，双向）=====
    'earth_related': {
        'slots': ['earth'],
        'question': '与%earth%相关的地球类实体有哪些？',
        'cypher': """
            MATCH (:earth {name:'%earth%'})-[:RELATED]-(m:earth)
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT m.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '与【%earth%】相关的实体：%RES%',
    },

    # ===== 生物的结构（Creature -[:STRUCT]-> Organ）=====
    'creature_organs': {
        'slots': ['creature'],
        'question': '生物%creature%由哪些器官构成？',
        'cypher': """
            MATCH (:creature {name:'%creature%'})-[:STRUCT]->(o:organ)
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT o.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '【%creature%】由以下器官构成：%RES%',
    },
    'organ_in_creatures': {
        'slots': ['organ'],
        'question': '器官%organ%属于哪些生物？',
        'cypher': """
            MATCH (c:creature)-[:STRUCT]->(:organ {name:'%organ%'})
            RETURN SUBSTRING(REDUCE(s='', x IN COLLECT(DISTINCT c.name) | s + '、' + x), 1) AS RES
        """,
        'answer': '包含器官【%organ%】的生物：%RES%',
    },
}
