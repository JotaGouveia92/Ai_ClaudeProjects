import { Accordion } from "@studio/design-system/components/accordion";
import { Button } from "@studio/design-system/components/button";
import { Checkbox, Radio, Segmented, Slider } from "@studio/design-system/components/choice";
import {
  Breadcrumbs,
  CheckList,
  Initials,
  Note,
  Row,
  Spinner,
} from "@studio/design-system/components/display";
import {
  Field,
  Input,
  SearchField,
  Select,
  Textarea,
} from "@studio/design-system/components/field";
import { Icon } from "@studio/design-system/components/icon";
import { Tag } from "@studio/design-system/components/tag";
import type { ReactNode } from "react";

/** Neutral words, as in sample-content.ts: they say what a place is for and claim nothing. */
const words = {
  en: {
    names: {
      buttons: "Buttons",
      tags: "Tags",
      fields: "Fields",
      choices: "Choices",
      questions: "Rows that open",
      rows: "List entries",
      notes: "Notes and lists",
      moving: "Finding the way",
    },
    main: "Main action",
    second: "Second action",
    quiet: "Quiet action",
    text: "Follow a link",
    small: "Small",
    off: "Not available",
    next: "Next",
    add: "Add",
    tags: ["All", "First kind", "Second kind", "New"],
    search: "Search",
    subject: "Subject",
    subjects: ["Choose one", "Ask for a price", "Book a visit"],
    name: "Name",
    nameHint: "As you would like to be called.",
    message: "Message",
    agree: "Keep me informed",
    more: "Another option",
    one: "By phone",
    two: "By email",
    view: "Show as",
    views: ["Day", "Week", "Month"],
    amount: "Amount",
    question: "A question customers really ask?",
    other: "Another question?",
    answer: "One or two sentences that answer it, in plain words.",
    person: "Person’s Name",
    detail: "What this person does",
    entry: "Name of this entry",
    note: "Something to know",
    noteText: "One sentence that helps a visitor decide.",
    points: ["First thing included", "Second thing included", "Third thing included"],
    home: "Home",
    level: "This group",
    here: "This page",
    trail: "Where you are",
    wait: "Loading",
  },
  pt: {
    names: {
      buttons: "Botões",
      tags: "Etiquetas",
      fields: "Campos de formulário",
      choices: "Escolhas",
      questions: "Linhas que abrem",
      rows: "Entradas de lista",
      notes: "Avisos e listas",
      moving: "Orientação",
    },
    main: "Ação principal",
    second: "Segunda ação",
    quiet: "Ação discreta",
    text: "Seguir uma ligação",
    small: "Pequeno",
    off: "Indisponível",
    next: "Seguinte",
    add: "Adicionar",
    tags: ["Tudo", "Um tipo", "Outro tipo", "Novo"],
    search: "Procurar",
    subject: "Assunto",
    subjects: ["Escolha um", "Pedir um preço", "Marcar uma visita"],
    name: "Nome",
    nameHint: "Como gosta de ser tratado ou tratada.",
    message: "Mensagem",
    agree: "Quero receber novidades",
    more: "Outra opção",
    one: "Por telefone",
    two: "Por email",
    view: "Ver por",
    views: ["Dia", "Semana", "Mês"],
    amount: "Quantidade",
    question: "Uma pergunta que os clientes fazem mesmo?",
    other: "Outra pergunta?",
    answer: "Uma ou duas frases que respondem, em palavras simples.",
    person: "Nome da Pessoa",
    detail: "O que esta pessoa faz",
    entry: "Nome desta entrada",
    note: "Algo a saber",
    noteText: "Uma frase que ajuda o visitante a decidir.",
    points: ["Primeira coisa incluída", "Segunda coisa incluída", "Terceira coisa incluída"],
    home: "Início",
    level: "Este grupo",
    here: "Esta página",
    trail: "Onde está",
    wait: "A carregar",
  },
};

function Group({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="grid min-w-0 gap-4 border-t py-6 @tablet:grid-cols-4">
      <h3 className="text-sm text-muted-foreground">{title}</h3>
      <div className="grid min-w-0 content-start gap-6 @tablet:col-span-3">{children}</div>
    </section>
  );
}

/** Every component of the design system, in whichever client's look surrounds it. */
export function ComponentSheet({ language }: { language: keyof typeof words }) {
  const say = words[language];
  const [first, second, third] = say.views as [string, string, string];
  return (
    <div className="mx-auto grid max-w-page px-4 @tablet:px-8">
      <Group title={say.names.buttons}>
        <div className="flex flex-wrap items-center gap-4">
          <Button size="large">{say.main}</Button>
          <Button size="large" variant="outline">
            {say.second}
          </Button>
          <Button size="large" variant="quiet">
            {say.quiet}
          </Button>
          <Button size="large" variant="text">
            {say.text}
            <Icon name="arrow" />
          </Button>
        </div>
        <div className="flex flex-wrap items-center gap-4">
          <Button>{say.main}</Button>
          <Button variant="outline">{say.second}</Button>
          <Button disabled>{say.off}</Button>
          <Button size="small">{say.small}</Button>
          <Button size="small" variant="quiet">
            {say.small}
          </Button>
          <Button size="icon" aria-label={say.next}>
            <Icon name="arrow" />
          </Button>
          <Button size="icon" variant="outline" aria-label={say.add}>
            <Icon name="plus" />
          </Button>
        </div>
      </Group>
      <Group title={say.names.tags}>
        <div className="flex flex-wrap gap-2">
          <Tag tone="strong">{say.tags[0]}</Tag>
          <Tag>{say.tags[1]}</Tag>
          <Tag tone="outline">{say.tags[2]}</Tag>
          <Tag tone="accent">{say.tags[3]}</Tag>
        </div>
      </Group>
      <Group title={say.names.fields}>
        <SearchField label={say.search} placeholder={say.search} />
        <div className="grid gap-6 @prose:grid-cols-2">
          <Field id="sheet-name" label={say.name} hint={say.nameHint}>
            <Input id="sheet-name" aria-describedby="sheet-name-hint" />
          </Field>
          <Field id="sheet-subject" label={say.subject}>
            <Select id="sheet-subject">
              {say.subjects.map((subject) => (
                <option key={subject}>{subject}</option>
              ))}
            </Select>
          </Field>
        </div>
        <Field id="sheet-message" label={say.message}>
          <Textarea id="sheet-message" />
        </Field>
      </Group>
      <Group title={say.names.choices}>
        <div className="grid gap-6 @prose:grid-cols-2">
          <div>
            <Checkbox defaultChecked>{say.agree}</Checkbox>
            <Checkbox>{say.more}</Checkbox>
            <Checkbox disabled>{say.off}</Checkbox>
          </div>
          <div>
            <Radio name="sheet-way" defaultChecked>
              {say.one}
            </Radio>
            <Radio name="sheet-way">{say.two}</Radio>
          </div>
          <Segmented
            legend={say.view}
            name="sheet-view"
            defaultValue="week"
            className="justify-self-start"
            options={[
              { value: "day", label: first },
              { value: "week", label: second },
              { value: "month", label: third },
            ]}
          />
          <Slider id="sheet-amount" label={say.amount} defaultValue={60} />
        </div>
      </Group>
      <Group title={say.names.questions}>
        <Accordion
          items={[
            { title: say.question, text: say.answer },
            { title: say.other, text: say.answer },
          ]}
        />
      </Group>
      <Group title={say.names.rows}>
        <div className="grid gap-4 @prose:grid-cols-2">
          <Row
            title={say.person}
            text={say.detail}
            before={<Initials name={say.person} />}
            after={<Tag>{say.tags[3]}</Tag>}
          />
          <Row
            title={say.entry}
            text={say.detail}
            after={
              <Button size="icon" variant="quiet" aria-label={say.next}>
                <Icon name="arrow" />
              </Button>
            }
          />
        </div>
      </Group>
      <Group title={say.names.notes}>
        <div className="grid items-start gap-6 @prose:grid-cols-2">
          <Note title={say.note}>{say.noteText}</Note>
          <CheckList items={say.points} />
        </div>
      </Group>
      <Group title={say.names.moving}>
        <div className="flex flex-wrap items-center justify-between gap-6">
          <Breadcrumbs
            label={say.trail}
            here={say.here}
            links={[
              { label: say.home, href: "#home" },
              { label: say.level, href: "#level" },
            ]}
          />
          <Spinner label={say.wait} />
        </div>
      </Group>
    </div>
  );
}
