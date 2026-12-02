import { useFile } from "../api";
import { useTopicColours, type PhraseStyle } from "./topicColours";

export type Topic = {
  id: string;
  name: string;
  title: string;
  tone: number;
  light: string;
  dark: string;
  steps: string[];
};
export type TopicGroup =
  | "section"
  | "expansion"
  | "record"
  | "anchor"
  | "phrase"
  | "lean"
  | "argument"
  | "proof"
  | "evidence"
  | "comparison";
export type TopicData = {
  topics: Topic[];
  phrase_style: PhraseStyle;
  by: Record<TopicGroup, Record<string, string[]>>;
};

export function useTopics(): TopicData | undefined {
  const data = useFile<TopicData>("./data/topics.json")?.value;
  useTopicColours(data?.topics, data?.phrase_style);
  return data;
}

export function topicFor(
  data: TopicData | undefined,
  group: TopicGroup,
  key?: string,
): Topic | undefined {
  const id = key && data?.by[group][key]?.[0];
  return id ? data?.topics.find((topic) => topic.id === id) : undefined;
}

export function topicProps(
  data: TopicData | undefined,
  group: TopicGroup,
  key?: string,
) {
  const topic = topicFor(data, group, key);
  return topic ? { "data-tone": topic.tone, "data-topic": topic.id } : {};
}
