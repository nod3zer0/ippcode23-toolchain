<?php
/**
 * Program for parsing IPPcode23 and generating its XML representation
 * @author Rene Ceska
 * @version 1.0
 */
$parser = new Parser();

//checks arguments count
if (count($argv) > 1) {
    if ($argv[1] == "--help") {
        $parser->print_help();
        exit(0);
    } else {
        exit(10);
    }
}

$parser->parse($mainXML);
$parser->write_out($mainXML);

/**
 * class for parsing IPPcode23
 *
 * @author Rene Ceska
 */
class Parser
{
    //contstant regexes used in this class
    //can be edited in __construct
    readonly string $stringRegex;
    readonly string $intRegex;
    readonly string $boolRegex;
    readonly string $labelRegex;
    readonly string $nilRegex;

    /**
     * prints help
     */
    public function print_help()
    {
        echo ("Skript typu filtr (parse.php v jazyce PHP 8.1) načte ze standardního vstupu zdrojový kód v IPP-\n");
        echo ("code23 (viz sekce 5), zkontroluje lexikální a syntaktickou správnost kódu a vypíše na standardní\n");
        echo ("výstup XML reprezentaci programu dle specifikace\n");
        echo ("Tento skript pracuje s těmito parametry:\n");
        echo ("• --help - vypíše nápovědu\n");
        echo ("Chybové návratové kódy specifické pro analyzátor:\n");
        echo ("• 21 - chybná nebo chybějící hlavička ve zdrojovém kódu zapsaném v IPPcode23;\n");
        echo ("• 22 - neznámý nebo chybný operační kód ve zdrojovém kódu zapsaném v IPPcode23;\n");
        echo ("• 23 - jiná lexikální nebo syntaktická chyba zdrojového kódu zapsaného v IPPcode23. \n");
    }

    /**
     * constructor
     * fills regexes
     */
    public function __construct()
    {
        $this->stringRegex = '/^([\p{L}0-9]|([^ \\\\n])|\\\[0-9][0-9][0-9])*$/u';
        $this->intRegex = '/^((([+|-]0(X|x))|0(X|x))([0-F]|[0-f])+|(([+|-]0(O|o))|0(O|o))[0-7]+|[0-9|+|-][0-9]*)$|^((([+|-]0(X|x))|0(X|x))([0-F]|[0-f])+_([0-F]|[0-f])+|(([+|-]0(O|o))|0(O|o))[0-7]+_[0-7]+|(([+|-][0-9]+_[0-9]+)|([0-9]+_[0-9]+)))$/';
        $this->boolRegex = '/^(true|false)$/';
        $this->labelRegex = '/^([\_\-\$\%\&\*\!\?a-zA-Z][\_\-\$\%\&\*\!\?a-zA-Z0-9]*)$/';
        $this->nilRegex = '/^nil$/';
    }

    /**
     * parses IPPcode23 from stdin and returns it as SimpleXMLElement trough reference
     */
    public function parse(&$mainXML)
    {

        $order = 1;
        $header = false;
        $mainXML = new SimpleXMLElement('<?xml version="1.0" encoding="UTF-8"?><program></program>', 0, false);
        $mainXML->addAttribute('language', 'IPPcode23');

        //main loop
        //reads stdin line by line
        while ($line = fgets(STDIN)) {
            $line = preg_replace('/\s+/', ' ', $line); //trims spaces to only one
            $commands = explode("#", trim($line))[0]; //gets rid of comments
            $commands = explode(" ",  $commands);

            if ($header == false) { //checks header

                if (trim(strtolower($commands[0])) == ".ippcode23" || trim($commands[0]) == ".ippcode23\n") {

                    $header = true;
                    continue;
                } else if (trim($line) == '' || explode(" ",  trim($line))[0][0] == '#' || trim($line) == '\n') {
                    continue;
                } else {
                    exit(21);
                }
            }
            $count = count($commands);
            //goes trought space separated line
            for ($i = 0; $i < $count; $i++) {

                //removes newlines and carrige returns
                foreach ($commands as &$command) {
                    $command = str_replace(array("\r", "\n"), '', $command);
                }
                //main switch whitch handless instructions
                switch (strtolower((string)$commands[$i])) {
                    case "move":
                    case "type":
                    case "strlen":
                    case "int2char":
                    case "not":
                        $numberOfArgs = 2;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        $this->parse_var($commands[$i + 1], $instruction, $arg1, 1);

                        //arg2
                        $this->parse_symb($commands[$i + 2], $instruction, $arg2, 2);

                        $i = $i + $numberOfArgs;
                        break;
                    case "createframe":
                    case "pushframe":
                    case "popframe":
                    case "return":
                    case "break":
                        $numberOfArgs = 0;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        break;
                    case "defvar":
                    case "pops":
                        $numberOfArgs = 1;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        $this->parse_var($commands[$i + 1], $instruction, $arg1, 1);

                        $i = $i + $numberOfArgs;
                        break;


                    case "read":
                        $numberOfArgs = 2;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        $this->parse_var($commands[$i + 1], $instruction, $arg1, 1);
                        //arg2
                        switch (strtolower($commands[$i + 2])) {
                            case "int":
                            case "string":
                            case "bool":
                                $arg2  = $instruction->addChild('arg2',  $commands[$i + 2]);
                                $arg2->addAttribute('type', 'type');
                                break;
                            default:
                                exit(23);
                        }

                        $i = $i + $numberOfArgs;
                        break;
                    case "call":
                    case "label":
                    case "jump":
                        $numberOfArgs = 1;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        //regex check
                        if (!preg_match($this->labelRegex, $commands[$i + 1])) {
                            exit(23);
                        }
                        //assigning to xml
                        $arg1  = $instruction->addChild('arg1', htmlspecialchars($commands[$i + 1], ENT_XML1 | ENT_COMPAT, 'UTF-8'));
                        $arg1->addAttribute('type', 'label');

                        $i = $i + $numberOfArgs;
                        break;

                    case "pushs":
                    case "write":
                    case "exit":
                    case "dprint":
                        $numberOfArgs = 1;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        $this->parse_symb($commands[$i + 1], $instruction, $arg1, 1);
                        $i = $i + $numberOfArgs;
                        break;
                    case "add":
                    case "sub":
                    case "mul":
                    case "idiv":
                    case "lt":
                    case "gt":
                    case "eq":
                    case "and":
                    case "or":
                    case "stri2int":
                    case "concat":
                    case "getchar":
                    case "setchar":
                        $numberOfArgs = 3;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        $this->parse_var($commands[$i + 1], $instruction, $arg1, 1);

                        //arg2
                        $this->parse_symb($commands[$i + 2], $instruction, $arg2, 2);
                        //arg3
                        $this->parse_symb($commands[$i + 3], $instruction, $arg3, 3);
                        $i = $i +  $numberOfArgs;
                        break;
                    case "jumpifeq":
                    case "jumpifneq":
                        $numberOfArgs = 3;
                        $this->check_count_of_params($commands, $numberOfArgs);

                        $instruction = $mainXML->addChild('instruction');
                        $instruction->addAttribute('order', $order);
                        $instruction->addAttribute('opcode', strtoupper((string)$commands[$i]));

                        //arg1
                        if (!preg_match($this->labelRegex, $commands[$i + 1])) {
                            exit(23);
                        }
                        $arg1  = $instruction->addChild('arg1', htmlspecialchars($commands[$i + 1], ENT_XML1 | ENT_COMPAT, 'UTF-8'));
                        $arg1->addAttribute('type', 'label');

                        //arg2
                        $this->parse_symb($commands[$i + 2], $instruction, $arg2, 2);
                        //arg3
                        $this->parse_symb($commands[$i + 3], $instruction, $arg3, 3);
                        $i = $i +  $numberOfArgs;
                        break;
                    case "":
                        continue 2;
                    default:

                        exit(22);

                        break;
                }
                $order++;
            }
        }
        return $mainXML;
    }

    /**
     * Prints xml object to stdout
     *
     * @param $mainXML xml which should be printed to stdout
     */
    public function write_out($mainXML)
    {
        $dom = dom_import_simplexml($mainXML)->ownerDocument;
        $dom->formatOutput = true;
        echo $dom->saveXML();
    }
    /**
     *  Parses symbol (what is symbol is specified in assigment)
     *
     * @param $commands array of commands
     * @param $instruction xml element to which we add child
     * @param $arg child element to be added with right name
     * @param $argnumber   number of arg
     */
    function parse_symb($commands, &$instruction, &$arg, $argnumber)
    {

        $symb = explode("@", $commands);
        switch ((string)$symb[0]) {
            case "GF":
            case "TF":
            case "LF":
                //regex check
                if (!preg_match($this->labelRegex, $symb[1])) {
                    exit(23);
                }
                //asigning value to xml
                $arg  = $instruction->addChild('arg' . $argnumber, strtoupper($symb[0]) . "@" . htmlspecialchars($symb[1], ENT_XML1 | ENT_COMPAT, 'UTF-8'));
                $arg->addAttribute('type', 'var');
                break;
            case "int":
                if (!preg_match($this->intRegex, $symb[1])) {
                    exit(23);
                }
                $arg  = $instruction->addChild('arg' . $argnumber, $symb[1]);
                $arg->addAttribute('type', 'int');
                break;
            case "bool":
                if (!preg_match($this->boolRegex, $symb[1])) {
                    exit(23);
                }
                $arg  = $instruction->addChild('arg' . $argnumber, strtolower($symb[1]));
                $arg->addAttribute('type', 'bool');
                break;
            case "string":
                if (!preg_match($this->stringRegex, $symb[1])) {
                    exit(23);
                }
                $arg  = $instruction->addChild('arg' . $argnumber, htmlspecialchars($symb[1], ENT_XML1 | ENT_COMPAT, 'UTF-8'));
                $arg->addAttribute('type', 'string');
                break;
            case "nil":
                if (!preg_match($this->nilRegex, $symb[1])) {
                    exit(23);
                }
                $arg  = $instruction->addChild('arg' . $argnumber, $symb[1]);
                $arg->addAttribute('type', 'nil');
                break;
            default:
                exit(23);
        }
        return $arg;
    }

    /**
     *  Parses variable (what is variable is specified in asigment)
     *
     * @param $commands array of commands
     * @param $instruction xml element to which we add child
     * @param $arg child element to be added with right name
     * @param $argnumber   number of arg
     */
    function parse_var($commands, &$instruction, &$arg, $argnumber)
    {

        $symb = explode("@", $commands);
        if (count($symb) != 2) {
            exit(23);
        }
        switch ((string)$symb[0]) {
            case "GF":
            case "TF":
            case "LF":
                if (!preg_match($this->labelRegex, $symb[1])) {
                    exit(23);
                }
                $arg  = $instruction->addChild('arg' . $argnumber, strtoupper($symb[0]) . "@" . htmlspecialchars($symb[1], ENT_XML1 | ENT_COMPAT, 'UTF-8'));
                $arg->addAttribute('type', 'var');
                break;
            default:
                exit(23);
        }
    }

    /**
     * Checks if number of arguments is correct
     *
     * @param $commands array of commands
     * @param $numberOfArgs number of arguments
     */
    function check_count_of_params($commands, $numberOfArgs)
    {
        if (count($commands) != $numberOfArgs + 1) {
            if (!(count($commands) == $numberOfArgs + 2 && $commands[count($commands) - 1] == "")) {
                echo ("wrong number of args");
                exit(23);
            }
        }
    }
}
