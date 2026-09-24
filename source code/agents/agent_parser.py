import re


class OutputParserException(Exception):
    pass


class AgentOutputParser:
    def __init__(self):
        self.action_wrapper = "#"
        self.action_splitter = ","

    def parse(self, response):
        #pattern = rf"{self.action_wrapper}(.+?){self.action_wrapper}"
        #pattern = rf"{self.action_wrapper}(.+)"
        #pattern = rf'\[[a-zA-Z\s\]]+'
        pattern = rf'#[a-zA-Z \[\]]+'
        
        #print(str(type(response)))
        #print(response)
        if(str(type(response))=="<class 'list'>"):
            res=""
            #print(response)
            for i in range(len(response)):
                #print(str(list(response[i].values())))
                res=res+str(list(response[i].values()))[2:-2]
            response = res
        #print(res)

        response_list = response.split('\n\n')
        index=[]
        for i in range(len(response_list)):
            if("Location: N/A" in response_list[i]):
                index.append(i)
                #response_list.pop(i)
        for i in range(len(index)):
            response_list.pop(index[i]-i)
        res=""
        for i in range(len(response_list)):
            res=res+"\n"+str(response_list[i])
        #print("\n\n\n")
        #print(res)
        #print("\n\n\n")
        response = res

        match = re.findall(pattern, response)
        print(match)
        if match:
            #action = match[-1]
            action = match
            if len(action) == 1:
                action = action[0].split(self.action_splitter)
            for i in range(len(action)):
                if(len(action[i])>0 and action[i][0]=="#"):
                    action[i]=action[i][1:]
                action[i] = action[i].strip()
            action = list(set(action))
        else:
            action = response

        #action = action.split(self.action_splitter)

        if len(action) == 0:
            raise OutputParserException("No action found")
        
        #return [a.strip() for a in action]
        #print(type(action))
        return action
            