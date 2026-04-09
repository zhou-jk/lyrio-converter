#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>

#include "tinystr.cpp"
#include "tinystr.h"
#include "tinyxml.cpp"
#include "tinyxml.h"
#include "tinyxmlerror.cpp"
#include "tinyxmlparser.cpp"

const int FILE_LENGTH_LIMIT = 1000;

struct subtask {
    int score;
    int id;
    std::vector<std::pair<std::string, std::string>> data;
    std::vector<int> dependencies;

    subtask() : score(0), id(0), data(), dependencies() {}
    subtask(int score, int id, std::vector<std::pair<std::string, std::string>> data,
            std::vector<int> dependencies)
        : score(score), id(id), data(data), dependencies(dependencies) {}
};

int main() {
    std::ofstream fout("config.yaml");

    TiXmlDocument prb;
    const std::string name_list[] = {"problem.xml", "problem.xml.polygon"};
    bool file_exist = false;
    for (std::string name : name_list) {
        if (prb.LoadFile(name.c_str())) {
            file_exist = true;
            break;
        }
    }

    if (!file_exist) {
        std::cout << "Failed to load file." << std::endl;
        return -1;
    }
    TiXmlElement *root = prb.FirstChildElement();
    if (root == NULL || root->ValueTStr() != "problem") {
        std::cout << "Cannot find problem." << std::endl;
        return 1;
    }

    int time_limit = 1000;
    double memory_limit = 512;

    std::string filename;
    std::vector<subtask> sub;
    std::map<std::string, int> group_map;
    int group_idx = 0;
    for (TiXmlElement *dd = root->FirstChildElement(); dd != NULL; dd = dd->NextSiblingElement()) {
        if (dd->ValueTStr() == "judging") {
            if (dd->FirstChildElement() == NULL) {
                std::cout << "Cannot find testcases." << std::endl;
                return 1;
            }
            for (TiXmlElement *testset = dd->FirstChildElement(); testset != NULL;
                 testset = testset->NextSiblingElement()) {
                static char full_input_path_pattern[FILE_LENGTH_LIMIT],
                    full_output_path_pattern[FILE_LENGTH_LIMIT];
                static char input_path_pattern[FILE_LENGTH_LIMIT], output_path_pattern[FILE_LENGTH_LIMIT];
                for (TiXmlElement *d = testset->FirstChildElement(); d != NULL; d = d->NextSiblingElement()) {
                    if (d->ValueTStr() == "time-limit") {
                        time_limit = atoi(d->GetText());
                    } else if (d->ValueTStr() == "memory-limit") {
                        memory_limit = atoi(d->GetText()) / 1048576.0;
                    } else if (d->ValueTStr() == "input-path-pattern") {
                        sprintf(full_input_path_pattern, "\"%s\"", d->GetText());
                        char *position = strrchr(full_input_path_pattern, '/');
                        if (position == NULL) {
                            strcpy(input_path_pattern, full_input_path_pattern);
                        } else {
                            strcpy(input_path_pattern, position);
                            input_path_pattern[0] = '\"';
                        }
                    } else if (d->ValueTStr() == "answer-path-pattern") {
                        sprintf(full_output_path_pattern, "\"%s\"", d->GetText());
                        char *position = strrchr(full_output_path_pattern, '/');
                        if (position == NULL) {
                            strcpy(output_path_pattern, full_output_path_pattern);
                        } else {
                            strcpy(output_path_pattern, position);
                            output_path_pattern[0] = '\"';
                        }
                    } else if (d->ValueTStr() == "tests") {
                        int id = 0;
                        for (TiXmlElement *c = d->FirstChildElement(); c != NULL;
                             c = c->NextSiblingElement()) {
                            if (c->ValueTStr() == "test") {
                                id++;
                                static char input_file[FILE_LENGTH_LIMIT], output_file[FILE_LENGTH_LIMIT];
                                sprintf(input_file, input_path_pattern, id);
                                sprintf(output_file, output_path_pattern, id);
                                const char* group_name_c = c->Attribute("group");
                                std::string group_name = "0";
                                if (group_name_c != nullptr) {
                                    group_name = std::string(group_name_c);
                                }
                                if (!group_map.count(group_name)) {
                                    group_map[group_name] = group_idx++;
                                    sub.emplace_back();
                                }
                                int group = group_map[group_name];
                                if (group >= (int)sub.size()) {
                                    sub.resize(group + 1);
                                }
                                sub[group].data.emplace_back(input_file, output_file);
                            }
                        }
                    } else if (d->ValueTStr() == "groups") {
                        for (TiXmlElement *c = d->FirstChildElement(); c != NULL;
                             c = c->NextSiblingElement()) {
                            if (c->ValueTStr() == "group") {
                                int name = atoi(c->Attribute("name"));
                                const char *score_str = c->Attribute("points");
                                int score = 0;
                                if (score_str != nullptr) {
                                    score = atoi(score_str);
                                }
                                sub[name].score = score;
                                TiXmlElement *dep = c->FirstChildElement();
                                if (dep != NULL && dep->ValueTStr() == "dependencies") {
                                    for (TiXmlElement *b = dep->FirstChildElement(); b != NULL;
                                         b = b->NextSiblingElement()) {
                                        if (b->ValueTStr() == "dependency") {
                                            int group = atoi(b->Attribute("group"));
                                            sub[name].dependencies.push_back(group);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    if (sub.empty()) {
        std::cout << "No subtasks." << std::endl;
        return 1;
    }

    fout << "timeLimit: " << time_limit << "\n";
    fout << "memoryLimit: " << (int)memory_limit << "\n";
    fout << "checker:\n";
    fout << "  type: lines\n";
    fout << "  caseSensitive: false\n";
    fout << "subtasks:\n";
    for (const auto &x : sub) {
        fout << "  - scoringType: GroupMin\n";
        fout << "    points: " << x.score << "\n";
        if (!x.dependencies.empty()) {
            fout << "    dependencies:\n";
            for (int group : x.dependencies) {
                fout << "      - " << group << "\n";
            }
        }
        fout << "    testcases:\n";
        for (const auto &[in, out] : x.data) {
            fout << "      - inputFile: " << in << "\n";
            fout << "        outputFile: " << out << "\n";
        }
    }
    std::cout << "Success." << std::endl;
    return 0;
}

