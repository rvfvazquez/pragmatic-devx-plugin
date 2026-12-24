# Envio da fatura por e-mail
Status: Review
Language: pt-BR
Version: 1.0.0

## 2. Problem Statement
Os clientes só veem uma fatura finalizada quando entram no sistema; muitos perdem o vencimento porque nada avisa que a fatura existe.

## 3. Goals & Non-Goals
**Objetivos:**
- Quando uma fatura é finalizada, o contato de cobrança do cliente a recebe por e-mail.

**Fora de escopo:**
- Lembretes de pagamento antes do vencimento.
- Reenvio manual pela interface do financeiro (feature futura).
- Notificações por SMS ou dentro do app.

## 4. Proposed Solution
Finalizar uma fatura enfileira um job de envio no job runner existente. O job reivindica a fatura, monta o e-mail com o PDF da fatura e envia pelo cliente `EmailProvider` existente. Um envio que falha é repetido; depois da última tentativa a fatura é marcada `failed`.

## 5. Technology Decisions

| Tema | Decisão | Alternativas consideradas | Justificativa |
|---|---|---|---|
| Processamento assíncrono | Job runner existente sobre PostgreSQL | Enviar dentro da requisição de finalização | O provedor leva até 10 s; o p95 da finalização precisa ficar abaixo de 300 ms. Nenhum componente novo |
| Envio de e-mail | Cliente `EmailProvider` existente (constituição) | Novo provedor | Já contratado e configurado |
| PDF | `InvoicePdfRenderer` existente, o mesmo do download da fatura | Novo gerador | Mesmo documento que o cliente baixa |
| Política de retry | 4 tentativas no total: a primeira e depois novas tentativas após 1 min, 5 min e 30 min | Retry ilimitado | Limitado; quedas do provedor raramente passam de 30 min |
| Proteção contra duplicidade | Reivindicação atômica (`pending` → `sending` num único UPDATE condicional) mais a chave de idempotência do provedor `invoice-<id>-<finalization id>` | Lock de linha durante o envio | A chamada ao provedor fica fora da transação; a chave impede um segundo envio após uma queda |
| Ponto de teste | Chamada de serviço `finalize_invoice()`; o job runner executa inline nos testes; `EmailProvider` substituído por um adaptador falso | Chamar o handler do job diretamente | A chamada de serviço é a fronteira pública que os critérios descrevem |

## 6. Technical Design
### 6.1 Interfaces
Nenhuma mudança de interface pública. `finalize_invoice(invoice_id)` mantém a assinatura e agora enfileira `deliver_invoice_email(invoice_id)`.
### 6.2 Data Model
`invoices.email_status`: `pending` | `sending` | `sent` | `failed` (coluna nova, padrão `pending`; linhas existentes preenchidas com `sent`).

#### Invariantes
- Uma fatura é enviada no máximo uma vez por finalização, quantos jobs rodarem: só o job cujo UPDATE condicional a moveu de `pending` para `sending` pode enviar, e todo envio leva a mesma chave de idempotência (AC-3, AC-4).
### 6.3 Behavior
1. A finalização define `email_status = pending` e enfileira o job.
2. O job executa `UPDATE invoices SET email_status = 'sending' WHERE id = ? AND email_status = 'pending'`; se nenhuma linha muda, outro job é dono do envio e este termina. Um retry do job dono leva a reivindicação no payload do job e pula o UPDATE.
3. Ele gera o PDF e envia pelo `EmailProvider` com a chave de idempotência. Em caso de sucesso, define `sent` e guarda o id da mensagem do provedor.
4. Num erro do provedor, ele lança exceção; o runner repete conforme a política. Depois da quarta tentativa com falha, define `failed`.
5. Uma varredura que roda a cada 5 minutos devolve ao caminho de retry, como tentativa com falha, uma fatura parada em `sending` há mais de 15 minutos (o job morreu sem lançar exceção), para que ela também termine em `sent` ou `failed`.

## 7. Acceptance Criteria
- AC-1: Dada uma fatura em rascunho com contato de cobrança, quando ela é finalizada, então o sistema DEVE enviar um e-mail a esse contato com o PDF da fatura anexado e definir `email_status` como `sent`.
- AC-2: Dado que o provedor de e-mail falha em todas as tentativas, quando o job de envio roda, então o sistema DEVE tentar o envio 4 vezes no total e então definir `email_status` como `failed`.
- AC-3: Dada uma fatura que não deveria ser enviada de novo porque seu `email_status` já é `sent`, quando o job de envio roda de novo, então o sistema NÃO DEVE enviar outro e-mail.
- AC-4: Dados dois jobs de envio da mesma fatura rodando ao mesmo tempo, quando ambos começam, então o sistema DEVE enviar exatamente um e-mail.
- AC-5: Dada qualquer tentativa de envio, quando ela é registrada em log, então a linha de log DEVE não conter conteúdo do PDF e DEVE mostrar o e-mail do contato mascarado.
- AC-6: Dada uma fatura parada em `sending` há mais de 15 minutos, quando a varredura roda, então o sistema DEVE contá-la como tentativa com falha e repeti-la, definindo `failed` quando as 4 tentativas se esgotarem.

## 8. Technical Considerations
- **Performance:** a finalização adiciona um insert na tabela de jobs; seu p95 fica abaixo de 300 ms.
- **Segurança:**
  - *Entrada não confiável:* N/A — o job recebe só um id interno de fatura.
  - *Autenticação:* N/A — nenhum ponto de entrada novo; o job roda dentro da plataforma.
  - *Autorização:* N/A — não há chamador; o destinatário é o próprio contato de cobrança da fatura.
  - *Dados sensíveis:* o e-mail contém valores da fatura; o PDF nunca vai para log e o e-mail do contato é registrado mascarado (AC-5).
  - *Caso de abuso:* um usuário finalizando repetidamente para lotar a caixa de entrada de um cliente; finalizar é uma mudança de status de mão única, então cada fatura é enviada no máximo uma vez (AC-3, AC-4).
- **Observabilidade:** cada tentativa registra `invoice_email.attempt` (`correlation_id` vindo da requisição de finalização, id da fatura, número da tentativa, resultado). O contador `billing_invoice_email_failed_total` incrementa quando uma fatura chega a `failed` (Failure signals, da constituição); o plantão do financeiro é alertado quando ele sobe 5 ou mais em 1 hora (Alerting, da constituição).
- **Dependências e integrações:** cliente `EmailProvider`, `InvoicePdfRenderer` e job runner existentes.
- **Breaking changes:** nenhuma.

## 9. Open Questions
Nenhuma.
