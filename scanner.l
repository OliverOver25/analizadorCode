%{
#include <stdio.h>
%}

%%

"if"             { printf("KEYWORD|if\n"); }
"return"         { printf("KEYWORD|return\n"); }
"=="             { printf("RELOP|==\n"); }
[0-9]+           { printf("NUMBER|%s\n", yytext); }
[a-zA-Z_][a-zA-Z0-9_]* { printf("IDENTIFIER|%s\n", yytext); }
"("|"["|")"|"]"|";"|"," { printf("PUNCT|%s\n", yytext); }
[ \t\r\n]+       { /* ignorar espacios */ }

%%

int main(int argc, char **argv) {
    if(argc > 1) {
        FILE *file = fopen(argv[1], "r");
        if(!file) { perror("No se puede abrir archivo"); return 1; }
        yyin = file;
    }
    yylex();
    return 0;
}
