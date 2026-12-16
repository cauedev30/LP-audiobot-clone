# LP do AudioBot para anúncios

Página usada nos anúncios do AudioBot. É separada do site oficial (https://audiobot.geniai.app/).

## Configurar

Tudo fica no bloco `CONFIG`, no topo do `index.html`:

| Campo | O que é | Vazio |
|---|---|---|
| `whatsapp` | número com 55 + DDD + número, só dígitos | o WhatsApp abre sem destinatário |
| `mensagem` | texto pronto dos botões que não são de plano | não deixe vazio |
| `pixelId` | ID do Pixel da Meta | o Pixel não carrega |

Os preços estão escritos no HTML. Se o site oficial mudar de preço, mude aqui também.

## Ver neste computador

    python -m http.server 8080

Depois abra http://localhost:8080/.

## Verificar

    python verificar.py             # antes de cada commit
    python verificar.py --publicar  # antes de rodar anúncio: exige número e Pixel

## Publicar

O `Dockerfile` serve a página com nginx na porta 80.
