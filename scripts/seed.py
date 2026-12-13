#!/usr/bin/env python3
"""Dados de demonstração para o Tastelume.

Só usa a biblioteca padrão do Python e fala com os serviços pela API pública (como a app).
É idempotente: pode ser executado várias vezes sem duplicar utilizadores, receitas ou comentários.

Uso (com o backend a correr):
    python scripts/seed.py
    python scripts/seed.py --host 192.168.1.20      # outro endereço
Todas as contas de demonstração usam a password:  Tastelume123
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import urllib.error
import urllib.request
import uuid
import zlib

PASSWORD = "Tastelume123"

USERS = [
    ("ana_cozinha", "Cozinha tradicional portuguesa, sem pressas.", ["Sopas", "Carnes", "Sobremesas"]),
    ("rui_chef", "Chef amador. Peixe fresco e muito alho.", ["Peixes", "Entradas"]),
    ("marta_veg", "Vegetariana desde 2015. Receitas simples e coloridas.", ["Vegetarianas", "Sopas"]),
    ("joao_doces", "Pastelaria caseira ao fim de semana.", ["Sobremesas", "Pequenos-almoços"]),
    ("sofia_mar", "Do Algarve para a tua mesa.", ["Peixes", "Massas e arroz"]),
    ("luca_pasta", "Italiano a viver em Lisboa. Massa fresca todos os dias.", ["Italiana", "Massas e arroz"]),
    ("mei_wok", "Wok, especiarias e cozinha de rua asiática.", ["Asiática", "Indiana"]),
    ("carla_brasil", "Sabores do Brasil com saudade de casa.", ["Brasileira", "Sobremesas", "Bebidas"]),
    ("pedro_grelha", "Churrasco ao fim de semana e carne bem tratada.", ["Carnes", "Portuguesa", "Mexicana"]),
    ("ines_fit", "Receitas leves, rápidas e equilibradas.", ["Vegetarianas", "Mediterrânica", "Pequenos-almoços"]),
]

# autor, título, categoria, descrição, ingredientes [(nome, qtd, unidade)], passos, minutos, doses, dificuldade, etiquetas
RECIPES = [
    ("ana_cozinha", "Caldo verde", "sopas", "A sopa mais portuguesa de todas.",
     [("batata", 500, "g"), ("couve galega", 200, "g"), ("cebola", 1, None), ("chouriço", 100, "g"), ("azeite", 4, "colheres de sopa")],
     ["Coze a batata com a cebola em água e sal.", "Tritura tudo e volta a levar ao lume.",
      "Corta a couve em tiras muito finas e junta à sopa durante 5 minutos.", "Serve com rodelas de chouriço e um fio de azeite."],
     40, 4, "facil", ["tradicional", "inverno"]),
    ("ana_cozinha", "Bacalhau à Brás", "peixes", "Clássico de lojas de petiscos e almoços de domingo.",
     [("bacalhau desfiado", 400, "g"), ("batata palha", 200, "g"), ("ovos", 6, None), ("cebola", 2, None), ("alho", 2, "dentes")],
     ["Refoga a cebola e o alho em azeite.", "Junta o bacalhau e mexe 5 minutos.", "Adiciona os ovos batidos e a batata palha, mexendo até ficar cremoso.", "Serve com salsa e azeitonas."],
     35, 4, "media", ["bacalhau", "clássico"]),
    ("ana_cozinha", "Arroz doce", "sobremesas", "Cremoso, com casca de limão e canela.",
     [("arroz", 200, "g"), ("leite", 1, "l"), ("açúcar", 150, "g"), ("gemas", 4, None), ("casca de limão", 1, None), ("canela", 1, "colher de chá")],
     ["Coze o arroz em água com a casca de limão.", "Junta o leite quente e o açúcar aos poucos.", "Retira do lume e envolve as gemas.", "Serve frio, decorado com canela."],
     60, 6, "media", ["doce", "tradicional"]),
    ("rui_chef", "Sardinhas assadas com salada de pimentos", "peixes", "O verão num prato.",
     [("sardinhas", 12, None), ("sal grosso", 2, "colheres de sopa"), ("pimentos", 3, None), ("azeite", 3, "colheres de sopa"), ("vinagre", 1, "colher de sopa")],
     ["Tempera as sardinhas com sal grosso e deixa repousar.", "Assa os pimentos, descasca e corta em tiras.", "Grelha as sardinhas 3 a 4 minutos de cada lado.", "Serve com a salada temperada com azeite e vinagre."],
     30, 4, "facil", ["verão", "grelhados"]),
    ("rui_chef", "Pastéis de bacalhau", "entradas", "Crocantes por fora, macios por dentro.",
     [("bacalhau cozido", 300, "g"), ("batata", 300, "g"), ("ovos", 2, None), ("salsa", 1, "molho"), ("cebola", 1, None)],
     ["Esmaga a batata e mistura com o bacalhau desfiado.", "Junta a cebola picada, a salsa e os ovos.", "Molda com duas colheres de sopa.", "Frita em óleo quente até dourar."],
     45, 6, "media", ["petisco", "frito"]),
    ("marta_veg", "Sopa de grão com espinafres", "sopas", "Reconfortante e cheia de proteína vegetal.",
     [("grão cozido", 400, "g"), ("espinafres", 200, "g"), ("cebola", 1, None), ("alho", 2, "dentes"), ("cominhos", 1, "colher de chá")],
     ["Refoga a cebola e o alho.", "Junta o grão, os cominhos e água a cobrir.", "Deixa cozer 20 minutos e adiciona os espinafres.", "Tritura parcialmente e serve quente."],
     35, 4, "facil", ["vegan", "proteína"]),
    ("marta_veg", "Salada de quinoa com legumes assados", "vegetarianas", "Colorida e pronta em meia hora.",
     [("quinoa", 200, "g"), ("curgete", 1, None), ("pimento vermelho", 1, None), ("tomate cherry", 150, "g"), ("limão", 1, None)],
     ["Coze a quinoa e deixa arrefecer.", "Assa os legumes a 200 °C durante 20 minutos.", "Mistura tudo e tempera com sumo de limão e azeite."],
     30, 2, "facil", ["vegan", "salada"]),
    ("marta_veg", "Lasanha de legumes", "vegetarianas", "Camadas de curgete, cogumelos e molho de tomate.",
     [("massa de lasanha", 250, "g"), ("curgete", 2, None), ("cogumelos", 250, "g"), ("molho de tomate", 500, "ml"), ("queijo", 150, "g")],
     ["Salteia os legumes.", "Alterna camadas de massa, legumes, molho e queijo.", "Leva ao forno a 180 °C durante 35 minutos."],
     75, 6, "media", ["forno", "vegetariano"]),
    ("joao_doces", "Pão de ló de Ovar", "sobremesas", "Húmido no centro, como manda a tradição.",
     [("ovos", 8, None), ("açúcar", 250, "g"), ("farinha", 120, "g")],
     ["Bate os ovos com o açúcar até triplicar de volume.", "Envolve a farinha peneirada com cuidado.", "Coze a 180 °C durante 20 minutos: o centro deve ficar húmido."],
     40, 8, "dificil", ["bolo", "tradicional"]),
    ("joao_doces", "Panquecas de aveia e banana", "pequenos-almocos", "Sem açúcar adicionado.",
     [("aveia", 100, "g"), ("banana madura", 2, None), ("ovos", 2, None), ("leite", 100, "ml")],
     ["Tritura todos os ingredientes.", "Deixa a massa repousar 5 minutos.", "Coze em frigideira antiaderente, dos dois lados."],
     15, 2, "facil", ["rápido", "saudável"]),
    ("sofia_mar", "Arroz de tamboril", "massas-arroz", "Malandrinho, com coentros frescos.",
     [("arroz carolino", 300, "g"), ("tamboril", 600, "g"), ("tomate", 3, None), ("coentros", 1, "molho"), ("camarão", 200, "g")],
     ["Faz um refogado de cebola, alho e tomate.", "Junta o tamboril e o camarão.", "Adiciona o arroz e água quente (2 partes por 1 de arroz).", "Cozinha 12 minutos e finaliza com coentros."],
     50, 4, "media", ["marisco", "algarve"]),
    ("sofia_mar", "Cataplana de amêijoas", "peixes", "Receita algarvia para partilhar.",
     [("amêijoas", 800, "g"), ("chouriço", 100, "g"), ("pimento", 1, None), ("tomate", 2, None), ("vinho branco", 1, "copo")],
     ["Coloca todos os ingredientes na cataplana.", "Fecha e leva ao lume vivo 10 minutos.", "Serve com pão alentejano."],
     25, 3, "facil", ["algarve", "marisco"]),
    ("sofia_mar", "Sumo de laranja e gengibre", "bebidas", "Um estalo de vitamina C.",
     [("laranjas", 4, None), ("gengibre", 1, "colher de chá"), ("hortelã", 4, "folhas")],
     ["Espreme as laranjas.", "Junta o gengibre ralado e a hortelã.", "Serve com gelo."],
     5, 2, "facil", ["rápido", "bebida"]),
    ("ana_cozinha", "Cozido à portuguesa", "carnes", "A panela mais generosa do país.",
     [("carne de vaca", 600, "g"), ("orelheira", 300, "g"), ("chouriço", 1, None), ("batatas", 6, None), ("couve", 1, None), ("cenouras", 3, None)],
     ["Coze as carnes e o chouriço em água com sal.", "Junta as batatas e as cenouras a meio da cozedura.", "Adiciona a couve nos últimos 10 minutos.", "Serve tudo fatiado com o caldo à parte."],
     120, 6, "media", ["tradicional", "domingo"]),
    ("ana_cozinha", "Francesinha", "portuguesa", "O prato do Porto, com molho picante.",
     [("pão de forma", 4, "fatias"), ("bife", 2, None), ("salsicha fresca", 2, None), ("fiambre", 4, "fatias"), ("queijo", 200, "g"), ("molho de francesinha", 400, "ml")],
     ["Grelha o bife e as salsichas.", "Monta a sanduíche com bife, salsicha e fiambre.", "Cobre com queijo e leva ao forno a gratinar.", "Rega com o molho quente e serve com batata frita."],
     45, 2, "dificil", ["porto", "molho"]),
    ("rui_chef", "Risotto de cogumelos", "italiana", "Cremoso, sem natas — só amido e paciência.",
     [("arroz arbóreo", 320, "g"), ("cogumelos porcini", 30, "g"), ("cebola", 1, None), ("vinho branco", 100, "ml"), ("caldo de legumes", 1, "l"), ("parmesão", 60, "g")],
     ["Salteia a cebola e os cogumelos hidratados.", "Junta o arroz e refresca com o vinho.", "Adiciona o caldo concha a concha, mexendo sempre.", "Fora do lume, envolve manteiga e parmesão."],
     40, 4, "media", ["italiano", "cremoso"]),
    ("sofia_mar", "Pad thai de camarão", "asiatica", "Doce, ácido e salgado no mesmo garfo.",
     [("massa de arroz", 200, "g"), ("camarão", 250, "g"), ("ovos", 2, None), ("molho de peixe", 3, "colheres de sopa"), ("amendoim", 50, "g"), ("broto de feijão", 100, "g")],
     ["Demola a massa em água tépida.", "Salteia o camarão e reserva.", "Faz os ovos mexidos na wok e junta a massa e o molho.", "Termina com camarão, brotos e amendoim triturado."],
     30, 2, "media", ["tailândia", "wok"]),
    ("marta_veg", "Tacos de feijão e milho", "mexicana", "Rápidos, coloridos e sem carne.",
     [("tortilhas", 8, None), ("feijão preto", 400, "g"), ("milho", 150, "g"), ("abacate", 1, None), ("coentros", 1, "molho"), ("limão", 1, None)],
     ["Aquece o feijão com cominhos e paprica.", "Mistura o milho com abacate em cubos, coentros e limão.", "Monta as tortilhas com feijão e a salsa de milho."],
     20, 4, "facil", ["méxico", "vegan"]),
    ("marta_veg", "Caril de grão (chana masala)", "indiana", "Especiarias quentes num molho de tomate.",
     [("grão cozido", 500, "g"), ("tomate triturado", 400, "g"), ("cebola", 1, None), ("garam masala", 2, "colheres de chá"), ("gengibre", 1, "colher de sopa"), ("coentros", 1, "molho")],
     ["Refoga cebola, gengibre e garam masala.", "Junta o tomate e deixa apurar 10 minutos.", "Adiciona o grão e cozinha mais 15 minutos.", "Serve com arroz basmati e coentros."],
     40, 4, "facil", ["índia", "vegan"]),
    ("joao_doces", "Brigadeiros", "brasileira", "A festa brasileira em miniatura.",
     [("leite condensado", 1, "lata"), ("chocolate em pó", 4, "colheres de sopa"), ("manteiga", 1, "colher de sopa"), ("granulado de chocolate", 100, "g")],
     ["Leva tudo ao lume brando mexendo sempre.", "Retira quando a massa despegar do fundo do tacho.", "Deixa arrefecer, molda bolinhas e passa por granulado."],
     30, 20, "facil", ["brasil", "festa"]),
    ("marta_veg", "Salada grega com feta", "mediterranica", "Fresca, simples e cheia de sol.",
     [("tomate", 3, None), ("pepino", 1, None), ("queijo feta", 200, "g"), ("azeitonas kalamata", 100, "g"), ("cebola roxa", 1, None), ("orégãos", 1, "colher de chá")],
     ["Corta o tomate, o pepino e a cebola em pedaços.", "Junta as azeitonas e o feta em cubos.", "Tempera com azeite, orégãos e um pouco de sal."],
     15, 4, "facil", ["grécia", "salada"]),
    ("luca_pasta", "Esparguete à carbonara", "italiana", "A verdadeira: ovo, guanciale e pecorino, sem natas.",
     [("esparguete", 320, "g"), ("guanciale", 150, "g"), ("gemas", 4, None), ("pecorino", 60, "g"), ("pimenta preta", 1, "colher de chá")],
     ["Coze a massa em água com sal.", "Aloura o guanciale sem gordura extra.", "Mistura as gemas com o pecorino e pimenta.", "Fora do lume, envolve a massa com o guanciale e o creme de ovo."],
     20, 4, "media", ["roma", "massa"]),
    ("luca_pasta", "Lasanha à bolonhesa", "italiana", "Ragù lento, bechamel e muitas camadas.",
     [("massa de lasanha", 300, "g"), ("carne picada", 500, "g"), ("polpa de tomate", 700, "g"), ("leite", 750, "ml"), ("manteiga", 60, "g"), ("farinha", 60, "g")],
     ["Faz o ragù e deixa apurar uma hora.", "Prepara o bechamel com manteiga, farinha e leite.", "Monta camadas de massa, ragù e bechamel.", "Leva ao forno a 180 °C durante 40 minutos."],
     120, 8, "dificil", ["forno", "família"]),
    ("luca_pasta", "Tiramisu", "sobremesas", "Café, mascarpone e cacau.",
     [("mascarpone", 500, "g"), ("ovos", 4, None), ("açúcar", 100, "g"), ("palitos la reine", 300, "g"), ("café forte", 300, "ml"), ("cacau", 2, "colheres de sopa")],
     ["Bate as gemas com o açúcar e junta o mascarpone.", "Envolve as claras em castelo.", "Molha os palitos no café e alterna com o creme.", "Refrigera 6 horas e polvilha com cacau."],
     30, 8, "media", ["sem forno", "café"]),
    ("mei_wok", "Frango teriyaki", "asiatica", "Brilhante, doce e salgado.",
     [("coxas de frango", 600, "g"), ("molho de soja", 4, "colheres de sopa"), ("mirin", 3, "colheres de sopa"), ("açúcar mascavado", 1, "colher de sopa"), ("gengibre", 1, "colher de chá")],
     ["Aloura o frango com a pele para baixo.", "Mistura o molho de soja, mirin, açúcar e gengibre.", "Junta o molho e deixa reduzir até caramelizar.", "Serve com arroz e sésamo."],
     30, 4, "facil", ["japão", "frango"]),
    ("mei_wok", "Gyozas de porco", "asiatica", "Douradas por baixo e macias por cima.",
     [("massa para gyoza", 30, None), ("carne de porco picada", 300, "g"), ("couve chinesa", 150, "g"), ("cebolinho", 3, "pés"), ("molho de soja", 2, "colheres de sopa")],
     ["Mistura a carne com couve, cebolinho e molho de soja.", "Recheia e fecha as massas em pregas.", "Aloura numa frigideira com óleo.", "Junta água, tapa e cozinha a vapor até evaporar."],
     60, 6, "dificil", ["dumplings", "petisco"]),
    ("mei_wok", "Caril de frango tikka masala", "indiana", "Molho cremoso de tomate e especiarias.",
     [("peito de frango", 600, "g"), ("iogurte natural", 150, "g"), ("garam masala", 2, "colheres de chá"), ("polpa de tomate", 400, "g"), ("leite de coco", 200, "ml")],
     ["Marina o frango no iogurte com especiarias.", "Grelha o frango em pedaços.", "Faz o molho com tomate, especiarias e leite de coco.", "Junta o frango e serve com arroz basmati."],
     50, 4, "media", ["índia", "caril"]),
    ("carla_brasil", "Feijoada brasileira", "brasileira", "Feijão preto e carnes, para um almoço longo.",
     [("feijão preto", 500, "g"), ("costelinha de porco", 400, "g"), ("linguiça", 2, None), ("bacon", 150, "g"), ("cebola", 2, None), ("alho", 4, "dentes")],
     ["Demola o feijão de véspera.", "Coze o feijão com as carnes até ficar macio.", "Faz um refogado de cebola, alho e bacon e junta à panela.", "Serve com arroz, couve e laranja."],
     180, 8, "dificil", ["brasil", "almoço"]),
    ("carla_brasil", "Pão de queijo", "brasileira", "Crocante por fora e elástico por dentro.",
     [("polvilho azedo", 500, "g"), ("leite", 250, "ml"), ("óleo", 125, "ml"), ("ovos", 2, None), ("queijo curado ralado", 200, "g")],
     ["Ferve o leite com o óleo e escalda o polvilho.", "Deixa arrefecer e junta os ovos.", "Incorpora o queijo e faz bolinhas.", "Leva ao forno a 200 °C durante 25 minutos."],
     45, 25, "media", ["lanche", "queijo"]),
    ("carla_brasil", "Caipirinha sem álcool", "bebidas", "Lima, açúcar e muito gelo.",
     [("limas", 2, None), ("açúcar", 2, "colheres de sopa"), ("água com gás", 200, "ml"), ("gelo", 1, "copo")],
     ["Corta as limas em gomos.", "Esmaga a lima com o açúcar no copo.", "Junta gelo e completa com água com gás."],
     5, 1, "facil", ["refrescante", "sem álcool"]),
    ("pedro_grelha", "Picanha grelhada", "carnes", "Só sal grosso e brasa forte.",
     [("picanha", 1, "kg"), ("sal grosso", 3, "colheres de sopa"), ("alho", 3, "dentes")],
     ["Corta a picanha em fatias grossas no sentido da gordura.", "Tempera apenas com sal grosso.", "Grelha em brasa forte, gordura para baixo primeiro.", "Deixa repousar 5 minutos antes de fatiar."],
     35, 5, "media", ["churrasco", "grelhados"]),
    ("pedro_grelha", "Bifanas à portuguesa", "portuguesa", "Porco marinado em alho, vinho e louro.",
     [("febras de porco", 600, "g"), ("vinho branco", 200, "ml"), ("alho", 5, "dentes"), ("louro", 2, "folhas"), ("papo-secos", 6, None)],
     ["Marina as febras em vinho, alho, louro e colorau.", "Cozinha a carne no molho até ficar tenra.", "Abre os papos-secos e coloca a carne com um pouco de molho."],
     40, 6, "facil", ["petisco", "sandes"]),
    ("pedro_grelha", "Burritos de carne", "mexicana", "Recheados, enrolados e tostados.",
     [("tortilhas grandes", 4, None), ("carne picada", 400, "g"), ("feijão vermelho", 250, "g"), ("arroz cozido", 200, "g"), ("queijo cheddar", 120, "g"), ("salsa de tomate", 150, "g")],
     ["Cozinha a carne com cominhos, paprica e alho.", "Junta o feijão e aquece.", "Recheia as tortilhas com arroz, carne, queijo e salsa.", "Enrola e tosta numa frigideira."],
     35, 4, "media", ["méxico", "jantar"]),
    ("ines_fit", "Bowl de iogurte com frutos vermelhos", "pequenos-almocos", "Pequeno-almoço pronto em cinco minutos.",
     [("iogurte grego", 200, "g"), ("frutos vermelhos", 100, "g"), ("granola", 40, "g"), ("mel", 1, "colher de chá")],
     ["Coloca o iogurte numa taça.", "Junta os frutos vermelhos e a granola.", "Finaliza com um fio de mel."],
     5, 1, "facil", ["rápido", "saudável"]),
    ("ines_fit", "Hummus com palitos de legumes", "entradas", "Grão, tahini e limão para partilhar.",
     [("grão cozido", 400, "g"), ("tahini", 3, "colheres de sopa"), ("limão", 1, None), ("alho", 1, "dente"), ("cenouras", 2, None), ("pepino", 1, None)],
     ["Tritura o grão com tahini, limão, alho e azeite.", "Ajusta a textura com água fria.", "Corta os legumes em palitos e serve com o hummus."],
     15, 4, "facil", ["vegan", "partilhar"]),
    ("ines_fit", "Shakshuka", "mediterranica", "Ovos escalfados em molho de tomate especiado.",
     [("ovos", 4, None), ("polpa de tomate", 400, "g"), ("pimento vermelho", 1, None), ("cebola", 1, None), ("cominhos", 1, "colher de chá"), ("paprica", 1, "colher de chá")],
     ["Refoga a cebola e o pimento.", "Junta tomate e especiarias e deixa reduzir.", "Abre quatro espaços e parte os ovos.", "Tapa e cozinha até as claras ficarem firmes."],
     30, 2, "facil", ["ovos", "brunch"]),
    ("ines_fit", "Sopa de abóbora e gengibre", "sopas", "Aveludada e reconfortante.",
     [("abóbora", 800, "g"), ("cenoura", 2, None), ("cebola", 1, None), ("gengibre", 1, "colher de chá"), ("leite de coco", 100, "ml")],
     ["Coze a abóbora, a cenoura e a cebola.", "Junta o gengibre e tritura.", "Finaliza com leite de coco."],
     35, 4, "facil", ["outono", "vegan"]),
    ("rui_chef", "Polvo à lagareiro", "peixes", "Polvo assado com batatas a murro e muito azeite.",
     [("polvo", 1.5, "kg"), ("batatas pequenas", 800, "g"), ("alho", 6, "dentes"), ("azeite", 200, "ml"), ("coentros", 1, "molho")],
     ["Coze o polvo até ficar macio.", "Assa as batatas com casca e dá-lhes um murro.", "Assa o polvo com alho e azeite.", "Serve com as batatas e coentros."],
     90, 4, "dificil", ["tradicional", "forno"]),
    ("joao_doces", "Pastéis de nata", "sobremesas", "Massa estaladiça e creme queimado.",
     [("massa folhada", 1, "rolo"), ("leite", 500, "ml"), ("açúcar", 250, "g"), ("gemas", 6, None), ("farinha", 40, "g"), ("canela", 1, "pau")],
     ["Forra formas com rodelas de massa folhada.", "Faz o creme com leite, farinha, açúcar e gemas.", "Enche as formas com o creme.", "Coze em forno muito quente até caramelizar."],
     60, 12, "dificil", ["pastelaria", "lisboa"]),
    ("sofia_mar", "Arroz de marisco", "massas-arroz", "Malandrinho e cheio de mar.",
     [("arroz carolino", 300, "g"), ("camarão", 300, "g"), ("amêijoas", 400, "g"), ("mexilhão", 400, "g"), ("tomate", 3, None), ("coentros", 1, "molho")],
     ["Coze o marisco e reserva o caldo.", "Faz um refogado de cebola, alho e tomate.", "Junta o arroz e o caldo quente.", "Acrescenta o marisco no fim e finaliza com coentros."],
     55, 4, "media", ["marisco", "domingo"]),
    ("marta_veg", "Limonada de hortelã", "bebidas", "Fresca, ácida e perfumada.",
     [("limões", 4, None), ("água fria", 1, "l"), ("açúcar", 80, "g"), ("hortelã", 1, "molho"), ("gelo", 1, "copo")],
     ["Espreme os limões.", "Dissolve o açúcar na água.", "Junta o sumo, a hortelã e o gelo."],
     10, 4, "facil", ["verão", "sem álcool"]),
]

COMMENTS = [
    "Fiz hoje e ficou delicioso!", "Obrigado pela receita, a família adorou.",
    "Acrescentei um pouco de piripiri e ficou ainda melhor.", "Quanto tempo posso guardar no frigorífico?",
    "Simples e rápida, vou repetir.", "Fiquei com água na boca só de ler.",
]


class Api:
    def __init__(self, host: str, ports: tuple[int, int, int, int], scheme: str = "http"):
        self.users, self.recipes, self.inter, self.activity = (f"{scheme}://{host}:{p}" for p in ports)

    @staticmethod
    def call(method, url, body=None, token=None, headers=None, raw=None, ok=(200, 201, 204)):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        hdr = {"Accept": "application/json"}
        if body is not None:
            hdr["Content-Type"] = "application/json"
        if token:
            hdr["Authorization"] = f"Bearer {token}"
        hdr.update(headers or {})
        req = urllib.request.Request(url, data=data, method=method, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                payload = r.read()
                return r.status, (json.loads(payload) if payload else None)
        except urllib.error.HTTPError as e:
            payload = e.read()
            try:
                return e.code, json.loads(payload) if payload else None
            except ValueError:
                return e.code, payload.decode(errors="replace")


def make_png(seed: int, size: int = 480) -> bytes:
    """PNG sem dependências: degradé suave com cores derivadas do `seed`."""
    def channel(k: int) -> int:
        return 90 + (seed * (37 + 23 * k) + 61 * k) % 140

    r0, g0, b0 = channel(0), channel(1), channel(2)
    rows = bytearray()
    for y in range(size):
        rows.append(0)  # filtro "None"
        t = y / (size - 1)
        for x in range(size):
            s = (x / (size - 1) + t) / 2
            rows += bytes((int(r0 + (255 - r0) * s * 0.5), int(g0 + (255 - g0) * s * 0.5), int(b0 + (255 - b0) * s * 0.5)))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 6)) + chunk(b"IEND", b""))


def multipart_png(png: bytes) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"foto.png\"\r\n"
            f"Content-Type: image/png\r\n\r\n").encode() + png + f"\r\n--{boundary}--\r\n".encode()
    return body, f"multipart/form-data; boundary={boundary}"


def ensure_user(api: Api, username: str, description: str, interests: list[str]) -> tuple[int, str]:
    email = f"{username}@tastelume.demo"
    status, tok = api.call("POST", f"{api.users}/auth/login", {"identifier": username, "password": PASSWORD})
    if status == 401:
        status, _ = api.call("POST", f"{api.users}/auth/register", {"username": username, "email": email, "password": PASSWORD})
        if status != 201:
            sys.exit(f"Falha ao registar {username}: {status}")
        status, tok = api.call("POST", f"{api.users}/auth/login", {"identifier": username, "password": PASSWORD})
    if status != 200:
        sys.exit(f"Falha no login de {username}: {status} {tok}")
    token = tok["access_token"]
    status, me = api.call("PATCH", f"{api.users}/users/me", {"description": description, "interests": interests}, token)
    if status != 200:
        sys.exit(f"Falha ao atualizar o perfil de {username}: {status} {me}")
    return me["id"], token


def seed(api: Api) -> None:
    ids: dict[str, int] = {}
    tokens: dict[str, str] = {}
    for username, desc, interests in USERS:
        ids[username], tokens[username] = ensure_user(api, username, desc, interests)
    print(f"Utilizadores: {', '.join(ids)}")

    recipe_ids: list[int] = []
    created = 0
    for n, (author, title, cat, desc, ingredients, steps, minutes, servings, difficulty, tags) in enumerate(RECIPES):
        _, mine = api.call("GET", f"{api.recipes}/users/{ids[author]}/recipes?limit=50")
        existing = next((r for r in (mine or []) if r["title"] == title), None)
        if existing:
            recipe_ids.append(existing["id"])
            continue
        body = {
            "title": title, "description": desc, "category": cat,
            "ingredients": [{"name": i[0], "quantity": i[1], "unit": i[2]} for i in ingredients],
            "preparation_steps": steps, "preparation_time": minutes, "servings": servings,
            "difficulty": difficulty, "tags": tags,
        }
        status, rec = api.call("POST", f"{api.recipes}/recipes", body, tokens[author])
        if status != 201:
            sys.exit(f"Falha ao criar «{title}»: {status} {rec}")
        png, ctype = multipart_png(make_png(n + 1))
        st, _ = api.call("POST", f"{api.recipes}/recipes/{rec['id']}/image", token=tokens[author], raw=png, headers={"Content-Type": ctype})
        if st != 200:
            print(f"  (aviso) imagem de «{title}» não carregada: {st}")
        recipe_ids.append(rec["id"])
        created += 1
    print(f"Receitas: {len(recipe_ids)} ({created} novas)")

    names = list(ids)
    # seguidores (409 = já existe)
    for i, a in enumerate(names):
        for b in (names[(i + 1) % len(names)], names[(i + 2) % len(names)]):
            api.call("POST", f"{api.users}/users/{ids[b]}/follow", token=tokens[a])
    # gostos e avaliações determinísticos
    for n, rid in enumerate(recipe_ids):
        for k, user in enumerate(names):
            if (n + k) % 3 != 0:
                api.call("POST", f"{api.inter}/recipes/{rid}/like", token=tokens[user])  # 409 = já gostou
            if (n * 2 + k) % 4 != 0:
                api.call("POST", f"{api.inter}/recipes/{rid}/ratings", {"score": 3 + (n + k) % 3}, tokens[user])
        _, comments = api.call("GET", f"{api.inter}/recipes/{rid}/comments?limit=1")
        if not comments:
            for k in range(2):
                user = names[(n + k + 1) % len(names)]
                api.call("POST", f"{api.inter}/recipes/{rid}/comments", {"text": COMMENTS[(n + k) % len(COMMENTS)]}, tokens[user])
        for v in range(2 + (n * 3) % 7):  # visitantes anónimos distintos
            api.call("POST", f"{api.recipes}/recipes/{rid}/view", headers={"X-Client-Id": f"seed-{rid}-{v}"})
    print("Seguidores, gostos, avaliações, comentários e visualizações criados.")

    # favoritos, partilhas e mensagens (só se ainda não existirem)
    _, cols = api.call("GET", f"{api.inter}/favorite-collections", token=tokens["marta_veg"])
    if not cols:
        _, col = api.call("POST", f"{api.inter}/favorite-collections", {"name": "Para fazer no fim de semana"}, tokens["marta_veg"])
        for rid in recipe_ids[:3]:
            api.call("POST", f"{api.inter}/favorite-collections/{col['id']}/recipes/{rid}", token=tokens["marta_veg"])
    _, shares = api.call("GET", f"{api.inter}/shares/received", token=tokens["rui_chef"])
    if not shares:
        api.call("POST", f"{api.inter}/recipes/{recipe_ids[0]}/share", {"recipient_username": "rui_chef"}, tokens["ana_cozinha"])
    _, convs = api.call("GET", f"{api.inter}/messages/conversations", token=tokens["ana_cozinha"])
    if not convs:
        api.call("POST", f"{api.inter}/messages/{ids['rui_chef']}", {"text": "Viste a minha receita de caldo verde?"}, tokens["ana_cozinha"])
        api.call("POST", f"{api.inter}/messages/{ids['ana_cozinha']}", {"text": "Vi! Vou experimentar no domingo."}, tokens["rui_chef"])
    print("Favoritos, partilha e mensagens de exemplo criados.")
    print(f"\nPronto. Entra na app com qualquer utilizador, p. ex. «ana_cozinha» / «{PASSWORD}».")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="localhost")
    p.add_argument("--ports", default="8001,8002,8003,8004", help="users,recipe,interaction,activity")
    args = p.parse_args()
    ports = tuple(int(x) for x in args.ports.split(","))
    seed(Api(args.host, ports))  # type: ignore[arg-type]


if __name__ == "__main__":
    main()
